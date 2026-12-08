from sqlalchemy.orm import Mapped, mapped_column

from capitalcompass.database import Base


class Support(Base):

    __abstract__ = True

    id: Mapped[int] = mapped_column(primary_key=True)
    designation: Mapped[str]

    @property
    def benefices(self) -> float:
        return self.montant_actuel - self.montant_investi

    @property
    def benefices_pct(self) -> float | None:
        if self.montant_investi > 0:
            return self.benefices / self.montant_investi * 100
        return None


class SupportMontants(Support):

    __abstract__ = True

    montant_investi: Mapped[float]
    montant_actuel: Mapped[float]