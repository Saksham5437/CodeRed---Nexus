from collections import deque

from app.ai.schemas.response import EvidenceItem, GraphPathItem, ResolvedEntityCandidate
from app.graph.schemas import GraphEdgeOut, GraphNodeOut


def build_evidence_items(
    *,
    nodes_by_id: dict[str, GraphNodeOut],
    edges: list[GraphEdgeOut],
    root_ids: list[str],
    max_items: int = 40,
) -> list[EvidenceItem]:
    """Construct verified evidence records anchored exclusively to retrieved graph nodes and edges."""
    hop_distances: dict[str, int] = {}
    queue: deque[tuple[str, int]] = deque((rid, 0) for rid in root_ids if rid in nodes_by_id)
    for rid in root_ids:
        if rid in nodes_by_id:
            hop_distances[rid] = 0

    while queue:
        cid, dist = queue.popleft()
        for edge in edges:
            nxt = (
                edge.target
                if edge.source == cid
                else (edge.source if edge.target == cid else None)
            )
            if nxt and nxt in nodes_by_id and nxt not in hop_distances:
                hop_distances[nxt] = dist + 1
                queue.append((nxt, dist + 1))

    items: list[EvidenceItem] = []
    for edge in edges[:max_items]:
        src = nodes_by_id.get(edge.source)
        dst = nodes_by_id.get(edge.target)
        if src is None or dst is None:
            continue
        hop = max(hop_distances.get(src.id, 1), hop_distances.get(dst.id, 1), 1)
        items.append(
            EvidenceItem(
                edge_id=edge.id,
                source_id=src.id,
                source_name=src.name,
                source_type=src.entity_type,
                relationship_type=edge.relationship_type.value,
                target_id=dst.id,
                target_name=dst.name,
                target_type=dst.entity_type,
                description=edge.description,
                hop=hop,
            )
        )
    return items


def build_graph_paths(
    *,
    nodes_by_id: dict[str, GraphNodeOut],
    edges: list[GraphEdgeOut],
    root_id: str,
    target_id: str | None = None,
    max_paths: int = 8,
    max_depth: int = 4,
) -> list[GraphPathItem]:
    """Derive human-readable graph paths strictly from retrieved edges."""
    if root_id not in nodes_by_id or not edges:
        return []

    adj: dict[str, list[tuple[str, GraphEdgeOut]]] = {}
    for edge in edges:
        adj.setdefault(edge.source, []).append((edge.target, edge))
        adj.setdefault(edge.target, []).append((edge.source, edge))

    results: list[GraphPathItem] = []

    if target_id and target_id in nodes_by_id and target_id != root_id:
        # Shortest-path BFS between two entities
        queue: deque[tuple[str, list[str], list[str], list[str]]] = deque(
            [(root_id, [root_id], [], [nodes_by_id[root_id].name])]
        )
        visited: set[str] = {root_id}
        while queue and len(results) < max_paths:
            cur, n_ids, e_ids, labels = queue.popleft()
            if len(e_ids) >= max_depth:
                continue
            for nxt, edge in adj.get(cur, []):
                if nxt not in nodes_by_id or edge.id in e_ids:
                    continue
                arrow = (
                    f"-[{edge.relationship_type.value}]->"
                    if edge.source == cur
                    else f"<-[{edge.relationship_type.value}]-"
                )
                next_labels = [*labels, arrow, nodes_by_id[nxt].name]
                next_nodes = [*n_ids, nxt]
                next_edges = [*e_ids, edge.id]
                if nxt == target_id:
                    results.append(
                        GraphPathItem(
                            node_ids=next_nodes,
                            edge_ids=next_edges,
                            summary=" ".join(next_labels),
                        )
                    )
                elif nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, next_nodes, next_edges, next_labels))
        return results

    # Multi-hop lineage paths fanning out from root_id
    bfs: deque[tuple[str, list[str], list[str], list[str]]] = deque(
        [(root_id, [root_id], [], [nodes_by_id[root_id].name])]
    )
    seen_prefixes: set[tuple[str, ...]] = {(root_id,)}
    while bfs and len(results) < max_paths:
        cur, n_ids, e_ids, labels = bfs.popleft()
        neighbors = [
            (nxt, edge)
            for nxt, edge in adj.get(cur, [])
            if nxt in nodes_by_id and nxt not in n_ids
        ]
        if not neighbors and e_ids:
            results.append(
                GraphPathItem(
                    node_ids=n_ids,
                    edge_ids=e_ids,
                    summary=" ".join(labels),
                )
            )
            continue
        if len(e_ids) >= max_depth:
            if e_ids:
                results.append(
                    GraphPathItem(
                        node_ids=n_ids,
                        edge_ids=e_ids,
                        summary=" ".join(labels),
                    )
                )
            continue
        for nxt, edge in neighbors:
            arrow = (
                f"-[{edge.relationship_type.value}]->"
                if edge.source == cur
                else f"<-[{edge.relationship_type.value}]-"
            )
            next_nodes = [*n_ids, nxt]
            next_edges = [*e_ids, edge.id]
            next_labels = [*labels, arrow, nodes_by_id[nxt].name]
            sig = tuple(next_nodes)
            if sig not in seen_prefixes:
                seen_prefixes.add(sig)
                bfs.append((nxt, next_nodes, next_edges, next_labels))

    if not results and edges:
        for edge in edges[:max_paths]:
            src = nodes_by_id.get(edge.source)
            dst = nodes_by_id.get(edge.target)
            if src and dst:
                results.append(
                    GraphPathItem(
                        node_ids=[src.id, dst.id],
                        edge_ids=[edge.id],
                        summary=f"{src.name} -[{edge.relationship_type.value}]-> {dst.name}",
                    )
                )
    return results


def format_evidence_for_llm(
    *,
    identified_entities: list[ResolvedEntityCandidate],
    nodes: list[GraphNodeOut],
    evidence: list[EvidenceItem],
    paths: list[GraphPathItem],
) -> str:
    """Serialize strictly bounded graph evidence for LLM synthesis (never whole DB)."""
    lines: list[str] = ["IDENTIFIED ENTITIES:"]
    for ent in identified_entities[:8]:
        lines.append(
            f"- {ent.name} (id={ent.id}, type={ent.entity_type.value}, "
            f"app={ent.application or 'n/a'}, mod={ent.module or 'n/a'}, db={ent.database_name or 'n/a'}): "
            f"{ent.description or 'No description'}"
        )

    lines.append("\nCONNECTED ENTITIES (bounded slice):")
    for node in nodes[:40]:
        lines.append(f"- {node.name} (id={node.id}, type={node.entity_type.value}): {node.description}")

    lines.append("\nVERIFIED RELATIONSHIPS:")
    if not evidence:
        lines.append("- None discovered within the selected traversal scope.")
    for item in evidence[:40]:
        desc = f" ({item.description})" if item.description else ""
        lines.append(
            f"- [hop {item.hop}] {item.source_name} ({item.source_type.value}) "
            f"-[{item.relationship_type}]-> {item.target_name} ({item.target_type.value}){desc}"
        )

    if paths:
        lines.append("\nDISCOVERED PATHS:")
        for p in paths[:8]:
            lines.append(f"- {p.summary}")

    return "\n".join(lines)
