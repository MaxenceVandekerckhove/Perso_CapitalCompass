from datetime import datetime

from sqlalchemy.orm import Mapped

from capitalcompass.models.support import Support


class PositionPea(Support):
    __tablename__ = "positions_pea"

    ticker: Mapped[str]
    quantite: Mapped[float]
    pru: Mapped[float]
    cours: Mapped[float]
    date_cours: Mapped[datetime | None]

    @property
    def montant_investi(self) -> float:
        return self.quantite * self.pru

    @property
    def montant_actuel(self) -> float:
        return self.quantite * self.cours