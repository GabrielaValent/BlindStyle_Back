from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Table, Text, Index
from sqlalchemy.orm import relationship
from src.models.base import Base, utc_now

# Tabela de associação entre sugestões e itens
suggestion_items = Table(
"suggestion_items",
Base.metadata,
Column("suggestion_id", Integer, ForeignKey("suggestions.id", ondelete="CASCADE"), primary_key=True),
Column("item_id", Integer, ForeignKey("items.id", ondelete="CASCADE"), primary_key=True),
Column("created_at", DateTime(timezone=True), nullable=False, default=utc_now)
)

class Suggestion(Base):
    """Modelo de Sugestão de looks"""
    __tablename__ = "suggestions"

    id = Column(Integer, primary_key=True, index=True)
    occasion = Column(String(100), nullable=False, index=True)
    weather = Column(String(50), nullable=True)
    style_preference = Column(String(100), nullable=True)
    ai_reasoning = Column(Text, nullable=True)  # Justificativa da IA

    # Relacionamentos
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    user = relationship("User", back_populates="suggestions")
    items = relationship(
        "Item", 
        secondary=suggestion_items, 
        backref="related_suggestions",
        lazy="selectin"
    )

    # Auditoria
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)

    # Índice composto
    __table_args__ = (
        Index('idx_user_occasion', 'user_id', 'occasion'),
    )

    def __repr__(self):
        return f"<Suggestion(id={self.id}, occasion='{self.occasion}', user_id={self.user_id})>"