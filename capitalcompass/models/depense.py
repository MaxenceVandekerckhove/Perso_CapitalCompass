from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from capitalcompass.models.categorie import Categorie
from capitalcompass.models.ligne_budget import LigneBudget


class Depense(LigneBudget):
    __tablename__ = "depenses"

    categorie_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    categorie: Mapped[Categorie] = relationship(back_populates="depenses")