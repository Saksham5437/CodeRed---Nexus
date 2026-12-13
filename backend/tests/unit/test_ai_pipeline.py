from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from app.ai.providers.base import LLMProviderError
from app.ai.providers.llm_provider import build_llm_provider, extract_json_object
from app.ai.services.cypher_validator import CypherValidationError, CypherValidator
from app.ai.services.entity_extractor import EntityExtractor
from app.ai.utils.context_manager import BoundedContextState
from app.config.settings import Settings
from app.core.exceptions import ConfigurationError


def test_llm_provider_requires_explicit_configuration() -> None:
    empty_settings = Settings(
        _env_file=None,
        LLM_PROVIDER="",
        LLM_API_KEY="",
        LLM_MODEL="gpt-4o-mini",
    )
    with pytest.raises(ConfigurationError) as exc_info:
        build_llm_provider(empty_settings)
    assert "not configured" in exc_info.value.message.lower()

    missing_key = Settings(
        _env_file=None,
        LLM_PROVIDER="openai",
        LLM_API_KEY="",
        LLM_MODEL="gpt-4o-mini",
    )
    with pytest.raises(ConfigurationError):
        build_llm_provider(missing_key)


async def test_llm_provider_handles_auth_and_timeout_without_leaking_key() -> None:
    settings = Settings(
        _env_file=None,
        LLM_PROVIDER="openai",
        LLM_API_KEY="sk-secret-key-99999",
        LLM_MODEL="gpt-4o-mini",
        LLM_TIMEOUT_SECONDS=5.0,
    )
    provider = build_llm_provider(settings)

    mock_response = MagicMock()
    mock_response.status_code = 401
    mock_response.text = "Invalid sk-secret-key-99999"

    with patch("app.ai.providers.llm_provider.httpx.AsyncClient") as client_cls:
        client_inst = AsyncMock()
        client_inst.__aenter__.return_value = client_inst
        client_inst.post.return_value = mock_response
        client_cls.return_value = client_inst

        with pytest.raises(LLMProviderError) as auth_err:
            await provider.generate("sys", "user")
    assert auth_err.value.code == "LLM_AUTH_FAILED"
    assert "sk-secret-key-99999" not in auth_err.value.message

    with patch("app.ai.providers.llm_provider.httpx.AsyncClient") as client_cls:
        client_inst = AsyncMock()
        client_inst.__aenter__.return_value = client_inst
        client_inst.post.side_effect = httpx.TimeoutException("read timeout")
        client_cls.return_value = client_inst

        with pytest.raises(LLMProviderError) as timeout_err:
            await provider.generate("sys", "user")
    assert timeout_err.value.code == "LLM_TIMEOUT"


def test_cypher_validator_blocks_destructive_and_unscoped_queries() -> None:
    validator = CypherValidator()

    valid = validator.validate_plan(
        template_name="traverse_upstream",
        workspace_id="ws-1",
        depth=3,
        limit=50,
        entity_ids=["tbl-customer"],
        relationship_types=["READS_FROM"],
    )
    assert valid.depth == 3
    assert "READ-ONLY" in valid.cypher_audit

    for dangerous in [
        "MATCH (n:Entity {workspace_id: $workspace_id}) DELETE n",
        "CREATE (n:Entity {id: 'x'}) RETURN n",
        "MATCH (n:Entity {workspace_id: $workspace_id}) SET n.name = 'hack'",
        "MATCH (n:Entity {workspace_id: $workspace_id}); DROP DATABASE neo4j",
        "MATCH (n:Entity) RETURN n",  # missing $workspace_id
        "MATCH (n:Entity {workspace_id: $workspace_id})-[r:HACK_REL]->(m:Entity) RETURN n",
    ]:
        with pytest.raises(CypherValidationError):
            validator.validate_cypher_text(dangerous)

    with pytest.raises(CypherValidationError):
        validator.validate_entity_id("tbl-1; DROP")


async def test_entity_extractor_classifies_intent_and_resolves_context_pronouns() -> None:
    extractor = EntityExtractor(llm_provider=None)
    ctx = BoundedContextState(
        recent_entities=[{"id": "tbl-customer", "name": "CUSTOMER_TABLE", "entity_type": "TABLE"}],
        last_intent="dependents_downstream",
        recent_turns_summary="- User: What depends on CUSTOMER_TABLE?",
    )

    res_impact = await extractor.extract(
        question="What will happen if I modify CUSTOMER_ID in the database?",
        context=ctx,
        use_llm=False,
    )
    assert res_impact.intent == "impact_change"
    assert any(ref.normalized_name == "CUSTOMER_ID" for ref in res_impact.entities)

    res_followup = await extractor.extract(
        question="What about its relationship with ORDER_SERVICE?",
        context=ctx,
        use_llm=False,
    )
    assert res_followup.intent == "relationship_between"
    names = [ref.normalized_name for ref in res_followup.entities]
    assert "CUSTOMER_TABLE" in names
    assert "ORDER_SERVICE" in names


def test_extract_json_object_strips_markdown_fences() -> None:
    raw = '```json\n{"direct_answer": "Confirmed path", "confidence_level": "high"}\n```'
    parsed = extract_json_object(raw)
    assert parsed == {"direct_answer": "Confirmed path", "confidence_level": "high"}
