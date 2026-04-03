from datetime import datetime

from sqlalchemy import CheckConstraint, Float, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Node(Base):
    __tablename__ = "nodes"

    id: Mapped[int] = mapped_column(primary_key=True)
    label: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False, default="text")
    content: Mapped[str | None] = mapped_column(Text)
    embedding: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    outgoing_edges: Mapped[list["Edge"]] = relationship(
        foreign_keys="Edge.source_id", back_populates="source", cascade="all, delete-orphan"
    )
    incoming_edges: Mapped[list["Edge"]] = relationship(
        foreign_keys="Edge.target_id", back_populates="target", cascade="all, delete-orphan"
    )

    __table_args__ = (
        CheckConstraint("type IN ('text', 'image', 'audio')", name="ck_node_type"),
    )


class Edge(Base):
    __tablename__ = "edges"

    id: Mapped[int] = mapped_column(primary_key=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False)
    target_id: Mapped[int] = mapped_column(ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False)
    weight: Mapped[float] = mapped_column(Float, nullable=False, default=0.5)
    relationship_label: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())

    source: Mapped["Node"] = relationship(foreign_keys=[source_id], back_populates="outgoing_edges")
    target: Mapped["Node"] = relationship(foreign_keys=[target_id], back_populates="incoming_edges")

    __table_args__ = (
        UniqueConstraint("source_id", "target_id", name="uq_edge_source_target"),
        CheckConstraint("weight >= 0.0 AND weight <= 1.0", name="ck_edge_weight"),
    )
