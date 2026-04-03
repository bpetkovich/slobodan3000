from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from database import engine, get_session
from graph import add_edge, add_node, get_full_graph, get_node, get_related_nodes, list_nodes
from models import Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="Slobodan3000", description="Neural-inspired knowledge graph system", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Schemas ---

class NodeCreate(BaseModel):
    label: str
    type: str = "text"
    content: str | None = None


class NodeResponse(BaseModel):
    id: int
    label: str
    type: str
    content: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class EdgeCreate(BaseModel):
    source_id: int
    target_id: int
    weight: float = Field(default=0.5, ge=0.0, le=1.0)
    relationship_label: str | None = None


class EdgeResponse(BaseModel):
    id: int
    source_id: int
    target_id: int
    weight: float
    relationship_label: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class RelatedNodeResponse(BaseModel):
    node: NodeResponse
    weight: float
    relationship: str | None
    edge_id: int


class GraphResponse(BaseModel):
    nodes: list[NodeResponse]
    edges: list[EdgeResponse]


# --- Routes ---

@app.post("/nodes", response_model=NodeResponse, status_code=201)
async def create_node(body: NodeCreate, session: AsyncSession = Depends(get_session)):
    node = await add_node(session, label=body.label, type=body.type, content=body.content)
    return node


@app.get("/nodes", response_model=list[NodeResponse])
async def read_nodes(session: AsyncSession = Depends(get_session)):
    return await list_nodes(session)


@app.post("/edges", response_model=EdgeResponse, status_code=201)
async def create_edge(body: EdgeCreate, session: AsyncSession = Depends(get_session)):
    source = await get_node(session, body.source_id)
    target = await get_node(session, body.target_id)
    if not source or not target:
        raise HTTPException(status_code=404, detail="Source or target node not found")
    edge = await add_edge(
        session,
        source_id=body.source_id,
        target_id=body.target_id,
        weight=body.weight,
        relationship_label=body.relationship_label,
    )
    return edge


@app.get("/graph", response_model=GraphResponse)
async def read_graph(session: AsyncSession = Depends(get_session)):
    data = await get_full_graph(session)
    return data


@app.get("/nodes/{node_id}/related", response_model=list[RelatedNodeResponse])
async def read_related(node_id: int, session: AsyncSession = Depends(get_session)):
    node = await get_node(session, node_id)
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")
    return await get_related_nodes(session, node_id)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8020, reload=True)
