from datetime import datetime

from sqlalchemy.orm import Mapped

from capitalcompass.models.support import Support


class PositionCrypto(Support):

    __tablename__ = "positions_crypto"

    identifiant: Mapped[str]
    quantite: Mapped[float]
    investi: Mapped[float]
    cours: Mapped[float]
    date_cours: Mapped[datetime | None]

    @property
    def montant_investi(self) -> float:
        return self.investi

    @property
    def montant_actuel(self) -> float:
        return self.quantite * self.cours