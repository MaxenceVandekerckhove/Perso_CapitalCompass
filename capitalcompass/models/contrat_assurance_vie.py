from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, relationship

from capitalcompass.models.support import Support

if TYPE_CHECKING:
    from capitalcompass.models.ligne_assurance_vie import LigneAssuranceVie


class ContratAssuranceVie(Support):
    """Un contrat d'assurance vie : ses montants sont la somme de ceux de ses lignes."""

    __tablename__ = "contrats_assurance_vie"

    date_ouverture: Mapped[date | None]

    lignes: Mapped[list["LigneAssuranceVie"]] = relationship(back_populates="contrat")

    @property
    def montant_investi(self) -> float:
        return sum(ligne.montant_investi for ligne in self.lignes)

    @property
    def montant_actuel(self) -> float:
        return sum(ligne.montant_actuel for ligne in self.lignes)

    @property
    def rendement_estime(self) -> float:
        return sum(ligne.rendement_estime or 0.0 for ligne in self.lignes)

    @property
    def date_huit_ans(self) -> date | None:
        if self.date_ouverture is None:
            return None
        try:
            return self.date_ouverture.replace(year=self.date_ouverture.year + 8)
        except ValueError:  # ouverture un 29 février
            return self.date_ouverture.replace(year=self.date_ouverture.year + 8, day=28)

    @property
    def huit_ans_atteints(self) -> bool | None:
        if self.date_huit_ans is None:
            return None
        return date.today() >= self.date_huit_ans

    @property
    def anciennete_mois(self) -> int | None:
        if self.date_ouverture is None:
            return None
        aujourd_hui = date.today()
        mois = (aujourd_hui.year - self.date_ouverture.year) * 12 + (
            aujourd_hui.month - self.date_ouverture.month
        )
        if aujourd_hui.day < self.date_ouverture.day:
            mois -= 1
        return max(mois, 0)