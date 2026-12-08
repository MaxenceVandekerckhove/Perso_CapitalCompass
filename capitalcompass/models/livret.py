from sqlalchemy.orm import Mapped

from capitalcompass.models.support import SupportMontants


class Livret(SupportMontants):
    __tablename__ = "livrets"

    montant_maximum: Mapped[float]  # le plafond du livret
    taux: Mapped[float]  # taux annuel, en %

    @property
    def taux_completion(self) -> float:
        return self.montant_actuel / self.montant_maximum * 100

    @property
    def reste_a_investir(self) -> float:
        return max(self.montant_maximum - self.montant_actuel, 0.0)

    @property
    def rendement_estime(self) -> float:
        return self.montant_actuel * self.taux / 100