import json
from collections.abc import Generator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.ai.providers.base import LLMProvider, LLMProviderError, LLMResponse
from app.ai.repositories.conversation_repository import ConversationRepository
from app.ai.services.assistant_service import AssistantService
from app.api.v1.endpoints.assistant import get_assistant_service
from app.auth.security import create_access_token, hash_password
from app.config.settings import Settings, get_settings
from app.dependencies.container import get_db_session
from app.graph.repository import GraphRepository
from app.main import create_application
from app.models import Base
from app.models.user import User
from app.models.workspace import Workspace
from app.repositories.workspace_repository import ActivityRepository, WorkspaceRepository
from tests.integration.test_graph_api import InMemoryNeo4jGraphRepository


class FakeLLMProvider(LLMProvider):
    """Deterministic test LLM returning grounded JSON based strictly on received evidence."""

    def __init__(self, mode: str = "ok") -> None:
        self.mode = mode
        self.calls: list[dict[str, str]] = []

    @property
    def provider_name(self) -> str:
        return "test_llm"

    @property
    def model_name(self) -> str:
        return "test-model-v1"

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        temperature: float = 0.0,
        max_tokens: int = 1024,
        json_mode: bool = False,
    ) -> LLMResponse:
        self.calls.append({"system": system_prompt, "user": user_prompt})
        if self.mode == "fail":
            raise LLMProviderError("Upstream LLM unavailable", code="LLM_PROVIDER_ERROR")

        if "Intent classification and entity extractor" in system_prompt or "entity extractor" in system_prompt:
            return LLMResponse(content="{}", model=self.model_name, provider=self.provider_name)

        payload = {
            "direct_answer": "Retrieved graph lineage connects CUSTOMER_ID to CUSTOMER_TABLE and downstream services.",
            "relationship_explanation": "CUSTOMER_TABLE contains CUSTOMER_ID and is accessed by CUSTOMER_SERVICE and ORDER_SERVICE.",
            "confirmed_facts": [
                "CUSTOMER_TABLE -[CONTAINS]-> CUSTOMER_ID",
                "ORDER_SERVICE -[READS_FROM]-> CUSTOMER_TABLE",
            ],
            "potential_impacts": [
                "Modifying CUSTOMER_ID may require schema and validation updates in ORDER_SERVICE."
            ],
            "limitations": ["Analysis is bounded to retrieved Neo4j records within depth limit."],
            "confidence_level": "high",
            "confidence_explanation": "Supported directly by retrieved Neo4j edges.",
            "next_actions": ["Inspect upstream and downstream edges of CUSTOMER_ID in Explorer."],
        }
        return LLMResponse(
            content=json.dumps(payload),
            model=self.model_name,
            provider=self.provider_name,
        )


@pytest.fixture
async def assistant_harness():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine, class_=Session, expire_on_commit=False)

    settings = Settings(
        _env_file=None,
        ENVIRONMENT="test",
        MYSQL_HOST="",
        JWT_SECRET_KEY="phase06-assistant-test-secret-key-min-len",
        LLM_PROVIDER="openai",
        LLM_API_KEY="test-key",
        LLM_MODEL="gpt-4o-mini",
        AI_RATE_LIMIT_PER_MINUTE=5,
    )
    app = create_application(settings=settings)
    fake_graph = InMemoryNeo4jGraphRepository()
    fake_llm = FakeLLMProvider()

    from fastapi import Depends

    def override_db() -> Generator[Session, None, None]:
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    def override_assistant_service(db: Session = Depends(override_db)) -> AssistantService:
        return AssistantService(
            settings=settings,
            workspace_repo=WorkspaceRepository(db),
            activity_repo=ActivityRepository(db),
            conversation_repo=ConversationRepository(db),
            graph_repo=fake_graph,  # type: ignore[arg-type]
            llm_provider=fake_llm,
        )

    app.dependency_overrides[get_db_session] = override_db
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_assistant_service] = override_assistant_service

    with session_factory() as db:
        user_a = User(
            full_name="Ada Lovelace",
            email="ada@example.com",
            password_hash=hash_password("StrongPassword!2026"),
            role="user",
            is_active=True,
            is_verified=True,
        )
        user_b = User(
            full_name="Alan Turing",
            email="alan@example.com",
            password_hash=hash_password("StrongPassword!2026"),
            role="user",
            is_active=True,
            is_verified=True,
        )
        db.add_all([user_a, user_b])
        db.flush()

        ws_a = Workspace(owner_id=user_a.id, name="Core Enterprise", description="Demo graph")
        ws_b = Workspace(owner_id=user_b.id, name="Other Workspace", description="Isolated")
        db.add_all([ws_a, ws_b])
        db.commit()
        db.refresh(user_a)
        db.refresh(user_b)
        db.refresh(ws_a)
        db.refresh(ws_b)

    await fake_graph.seed_demo_dataset(workspace_id=str(ws_a.id))

    token_a = create_access_token(str(user_a.id), "user", settings)
    token_b = create_access_token(str(user_b.id), "user", settings)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        yield {
            "app": app,
            "client": client,
            "ws_a": str(ws_a.id),
            "ws_b": str(ws_b.id),
            "headers_a": {"Authorization": f"Bearer {token_a}"},
            "headers_b": {"Authorization": f"Bearer {token_b}"},
            "llm": fake_llm,
            "graph": fake_graph,
            "settings": settings,
            "session_factory": session_factory,
        }

    engine.dispose()


async def test_assistant_unauthenticated_and_workspace_isolation(assistant_harness) -> None:
    client: AsyncClient = assistant_harness["client"]
    ws_a = assistant_harness["ws_a"]
    ws_b = assistant_harness["ws_b"]
    headers_a = assistant_harness["headers_a"]
    headers_b = assistant_harness["headers_b"]

    unauth = await client.get(f"/api/v1/assistant/suggestions?workspace_id={ws_a}")
    assert unauth.status_code == 401

    cross_ws = await client.post(
        "/api/v1/assistant/query",
        headers=headers_b,
        json={"workspace_id": ws_a, "question": "What happens if CUSTOMER_ID changes?"},
    )
    assert cross_ws.status_code == 403

    empty_ws_sug = await client.get(
        f"/api/v1/assistant/suggestions?workspace_id={ws_b}", headers=headers_b
    )
    assert empty_ws_sug.status_code == 200
    assert empty_ws_sug.json()["has_entities"] is False
    assert empty_ws_sug.json()["suggestions"] == []

    pop_sug = await client.get(
        f"/api/v1/assistant/suggestions?workspace_id={ws_a}", headers=headers_a
    )
    assert pop_sug.status_code == 200
    assert pop_sug.json()["has_entities"] is True
    assert len(pop_sug.json()["suggestions"]) >= 3


async def test_assistant_query_evidence_followup_and_conversation_crud(assistant_harness) -> None:
    client: AsyncClient = assistant_harness["client"]
    ws_a = assistant_harness["ws_a"]
    headers_a = assistant_harness["headers_a"]
    headers_b = assistant_harness["headers_b"]

    # 1. Exact entity resolution & graph-grounded response
    res1 = await client.post(
        "/api/v1/assistant/query",
        headers=headers_a,
        json={
            "workspace_id": ws_a,
            "question": "What will happen if I modify CUSTOMER_ID in the database?",
        },
    )
    assert res1.status_code == 200
    body1 = res1.json()
    conv_id = body1["conversation_id"]
    sr1 = body1["structured_response"]
    assert sr1["status"] == "answered"
    assert sr1["identified_entities"][0]["name"] == "CUSTOMER_ID"
    assert len(sr1["evidence"]) >= 1
    assert any(a["action_type"] == "open_explorer" for a in sr1["suggested_actions"])
    assert sr1["confidence"]["level"] == "high"

    # 2. Follow-up question relying on bounded context ("its relationship with ORDER_SERVICE")
    res2 = await client.post(
        "/api/v1/assistant/query",
        headers=headers_a,
        json={
            "workspace_id": ws_a,
            "conversation_id": conv_id,
            "question": "What about its relationship with ORDER_SERVICE?",
        },
    )
    assert res2.status_code == 200
    sr2 = res2.json()["structured_response"]
    resolved_names = {e["name"] for e in sr2["identified_entities"]}
    assert "CUSTOMER_ID" in resolved_names
    assert "ORDER_SERVICE" in resolved_names

    # 3. Missing entity reports honest not_found without fabricating nodes
    missing_res = await client.post(
        "/api/v1/assistant/query",
        headers=headers_a,
        json={
            "workspace_id": ws_a,
            "question": "What depends on NONEXISTENT_BILLING_QUEUE?",
        },
    )
    assert missing_res.status_code == 200
    assert missing_res.json()["structured_response"]["status"] == "not_found"

    # 4. Ambiguous match prompts clarification instead of guessing
    ambig_res = await client.post(
        "/api/v1/assistant/query",
        headers=headers_a,
        json={
            "workspace_id": ws_a,
            "question": "What does CUSTOMER connect to?",
        },
    )
    assert ambig_res.status_code == 200
    ambig_sr = ambig_res.json()["structured_response"]
    assert ambig_sr["status"] == "clarification_required"
    assert len(ambig_sr["clarification_candidates"]) >= 2

    # 5. Conversation CRUD + cross-user protection
    list_res = await client.get(
        f"/api/v1/assistant/conversations?workspace_id={ws_a}", headers=headers_a
    )
    assert list_res.status_code == 200
    assert list_res.json()["total"] >= 1

    detail_res = await client.get(
        f"/api/v1/assistant/conversations/{conv_id}", headers=headers_a
    )
    assert detail_res.status_code == 200
    assert len(detail_res.json()["messages"]) == 4  # 2 user + 2 assistant turns

    other_read = await client.get(
        f"/api/v1/assistant/conversations/{conv_id}", headers=headers_b
    )
    assert other_read.status_code == 403

    rename_res = await client.patch(
        f"/api/v1/assistant/conversations/{conv_id}",
        headers=headers_a,
        json={"title": "Customer ID Impact Session"},
    )
    assert rename_res.status_code == 200
    assert rename_res.json()["title"] == "Customer ID Impact Session"

    del_res = await client.delete(
        f"/api/v1/assistant/conversations/{conv_id}", headers=headers_a
    )
    assert del_res.status_code == 204


async def test_assistant_rate_limit_and_llm_failure_honesty(assistant_harness) -> None:
    client: AsyncClient = assistant_harness["client"]
    ws_a = assistant_harness["ws_a"]
    headers_a = assistant_harness["headers_a"]
    llm: FakeLLMProvider = assistant_harness["llm"]

    # LLM provider failure returns explicit 502 error rather than fake answer
    llm.mode = "fail"
    fail_res = await client.post(
        "/api/v1/assistant/query",
        headers=headers_a,
        json={"workspace_id": ws_a, "question": "Explain CUSTOMER_ID impact"},
    )
    assert fail_res.status_code == 502
    assert fail_res.json()["code"] == "LLM_PROVIDER_ERROR"

    llm.mode = "ok"
    # Rate limit enforced (configured to 5/min)
    for _ in range(4):
        ok_res = await client.post(
            "/api/v1/assistant/query",
            headers=headers_a,
            json={"workspace_id": ws_a, "question": "Explain workspace architecture"},
        )
        assert ok_res.status_code == 200

    limited = await client.post(
        "/api/v1/assistant/query",
        headers=headers_a,
        json={"workspace_id": ws_a, "question": "One too many"},
    )
    assert limited.status_code == 429
