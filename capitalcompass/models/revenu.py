from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from capitalcompass.models.categorie import Categorie
from capitalcompass.models.ligne_budget import LigneBudget


class Revenu(LigneBudget):
    __tablename__ = "revenus"

    categorie_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    categorie: Mapped[Categorie] = relationship(back_populates="revenus")