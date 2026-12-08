from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from capitalcompass.models.contrat_assurance_vie import ContratAssuranceVie
from capitalcompass.models.support import SupportMontants

TYPES_SUPPORT = {
    "fonds_euros": "Fonds en euros",
    "unites_compte": "Unités de compte",
    "immobilier": "Immobilier (SCPI, SCI)",
    "autre": "Autre",
}


class LigneAssuranceVie(SupportMontants):

    __tablename__ = "lignes_assurance_vie"

    type_support: Mapped[str]
    taux: Mapped[float | None]  # taux annuel en %, facultatif
    contrat_id: Mapped[int] = mapped_column(ForeignKey("contrats_assurance_vie.id"))

    contrat: Mapped[ContratAssuranceVie] = relationship(back_populates="lignes")

    @property
    def type_libelle(self) -> str:
        return TYPES_SUPPORT.get(self.type_support, self.type_support)

    @property
    def rendement_estime(self) -> float | None:
        if self.taux is None:
            return None
        return self.montant_actuel * self.taux / 100