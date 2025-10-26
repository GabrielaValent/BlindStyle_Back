from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey, Index, UniqueConstraint
from sqlalchemy.orm import relationship
from src.models.base import Base, utc_now

class Analysis(Base):
    """Modelo para armazenar análises de combinações de roupas"""
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    analysis = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now, index=True)

    # Relacionamento com ClothingAnalysis
    clothing_analyses = relationship(
        "ClothingAnalysis", 
        back_populates="analysis",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Analysis(id={self.id}, created_at={self.created_at})>"

class ClothingAnalysis(Base):
    """Modelo para associar análises com itens de roupa"""
    __tablename__ = "clothing_analyses"

    id = Column(Integer, primary_key=True, index=True)
    clothing_id1 = Column(
        Integer, 
        ForeignKey("items.id", ondelete="CASCADE"), 
        nullable=False,
        index=True
    )
    clothing_id2 = Column(
        Integer, 
        ForeignKey("items.id", ondelete="CASCADE"), 
        nullable=True,
        index=True
    )
    analysis_id = Column(
        Integer, 
        ForeignKey("analyses.id", ondelete="CASCADE"), 
        nullable=False,
        index=True
    )
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)

    # Relacionamentos
    analysis = relationship("Analysis", back_populates="clothing_analyses")
    item1 = relationship("Item", foreign_keys=[clothing_id1], backref="analyses_as_item1")
    item2 = relationship("Item", foreign_keys=[clothing_id2], backref="analyses_as_item2")

    # Evita análises duplicadas da mesma combinação
    __table_args__ = (
        UniqueConstraint('clothing_id1', 'clothing_id2', 'analysis_id', name='uq_clothing_analysis'),
        Index('idx_clothing_pair', 'clothing_id1', 'clothing_id2'),
    )

    def __repr__(self):
        return f"<ClothingAnalysis(id={self.id}, item1={self.clothing_id1}, item2={self.clothing_id2})>"