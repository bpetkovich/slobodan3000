from sqlalchemy import or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from models import Edge, Node


async def add_node(session: AsyncSession, label: str, type: str = "text", content: str | None = None) -> Node:
    node = Node(label=label, type=type, content=content)
    session.add(node)
    await session.commit()
    await session.refresh(node)
    return node


async def get_node(session: AsyncSession, node_id: int) -> Node | None:
    return await session.get(Node, node_id)


async def get_node_by_label(session: AsyncSession, label: str) -> Node | None:
    result = await session.execute(select(Node).where(Node.label == label))
    return result.scalar_one_or_none()


async def list_nodes(session: AsyncSession) -> list[Node]:
    result = await session.execute(select(Node).order_by(Node.created_at.desc()))
    return list(result.scalars().all())


async def add_edge(
    session: AsyncSession,
    source_id: int,
    target_id: int,
    weight: float = 0.5,
    relationship_label: str | None = None,
) -> Edge:
    """Create or strengthen an edge between two nodes."""
    result = await session.execute(
        select(Edge).where(Edge.source_id == source_id, Edge.target_id == target_id)
    )
    existing = result.scalar_one_or_none()

    if existing:
        new_weight = min(1.0, existing.weight + 0.1)
        await session.execute(
            update(Edge).where(Edge.id == existing.id).values(weight=new_weight)
        )
        await session.commit()
        await session.refresh(existing)
        return existing

    edge = Edge(
        source_id=source_id,
        target_id=target_id,
        weight=weight,
        relationship_label=relationship_label,
    )
    session.add(edge)
    await session.commit()
    await session.refresh(edge)
    return edge


async def get_related_nodes(session: AsyncSession, node_id: int) -> list[dict]:
    """Get nodes related to a given node, sorted by edge weight descending."""
    result = await session.execute(
        select(Edge)
        .where(or_(Edge.source_id == node_id, Edge.target_id == node_id))
        .options(selectinload(Edge.source), selectinload(Edge.target))
        .order_by(Edge.weight.desc())
    )
    edges = result.scalars().all()

    related = []
    for edge in edges:
        other = edge.target if edge.source_id == node_id else edge.source
        related.append({
            "node": other,
            "weight": edge.weight,
            "relationship": edge.relationship_label,
            "edge_id": edge.id,
        })
    return related


async def get_full_graph(session: AsyncSession) -> dict:
    """Return the full graph for visualization."""
    nodes = await session.execute(select(Node))
    edges = await session.execute(select(Edge))
    return {
        "nodes": list(nodes.scalars().all()),
        "edges": list(edges.scalars().all()),
    }


async def get_stats(session: AsyncSession) -> dict:
    node_result = await session.execute(select(Node))
    edge_result = await session.execute(select(Edge))
    nodes = list(node_result.scalars().all())
    edges = list(edge_result.scalars().all())
    return {"node_count": len(nodes), "edge_count": len(edges)}


async def search_nodes(session: AsyncSession, query: str) -> list[Node]:
    """Simple label-based search."""
    result = await session.execute(
        select(Node).where(Node.label.ilike(f"%{query}%")).order_by(Node.created_at.desc())
    )
    return list(result.scalars().all())
