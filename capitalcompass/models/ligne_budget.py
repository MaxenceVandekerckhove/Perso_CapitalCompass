from sqlalchemy.orm import Mapped, mapped_column

from capitalcompass.database import Base

MENSUEL = "mensuel"
ANNUEL = "annuel"
PERIODICITES = {MENSUEL: "Par mois", ANNUEL: "Par an"}


class LigneBudget(Base):
    """Base commune des revenus et des dépenses (jamais utilisée directement)."""

    __abstract__ = True

    id: Mapped[int] = mapped_column(primary_key=True)
    designation: Mapped[str]
    montant: Mapped[float]  # montant tel que saisi...
    periodicite: Mapped[str]  # ...pour cette périodicité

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