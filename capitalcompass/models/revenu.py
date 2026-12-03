from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from capitalcompass.database import Base
from capitalcompass.models.categorie import Categorie

MENSUEL = "mensuel"
ANNUEL = "annuel"
PERIODICITES = {MENSUEL: "Par mois", ANNUEL: "Par an"}


class Revenu(Base):
    __tablename__ = "revenus"

    id: Mapped[int] = mapped_column(primary_key=True)
    designation: Mapped[str]
    montant: Mapped[float]  # montant tel que saisi...
    periodicite: Mapped[str]  # ...pour cette périodicité
    categorie_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))

    categorie: Mapped[Categorie] = relationship(back_populates="revenus")

    @property
    def montant_mensuel(self) -> float:
        if self.periodicite == ANNUEL:
            return self.montant / 12
        return self.montant

    @property
    def montant_annuel(self) -> float:
        if self.periodicite == MENSUEL:
            return self.montant * 12
        return self.montant

    @property
    def montant_5_ans(self) -> float:
        return self.montant_annuel * 5

    @property
    def montant_10_ans(self) -> float:
        return self.montant_annuel * 10