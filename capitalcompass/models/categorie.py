from typing import TYPE_CHECKING

from sqlalchemy import UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from capitalcompass.database import Base

if TYPE_CHECKING:  # uniquement pour l'éditeur, évite un import circulaire
    from capitalcompass.models.revenu import Revenu

TYPE_REVENU = "revenu"
TYPE_DEPENSE = "depense"
TYPES_CATEGORIE = {
    TYPE_REVENU: "Revenus",
    TYPE_DEPENSE: "Dépenses",
}


class Categorie(Base):
    __tablename__ = "categories"
    __table_args__ = (UniqueConstraint("type", "nom"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str]
    type: Mapped[str]

    revenus: Mapped[list["Revenu"]] = relationship(back_populates="categorie")

    @property
    def est_utilisee(self) -> bool:
        return len(self.revenus) > 0