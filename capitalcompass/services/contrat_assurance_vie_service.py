from datetime import date

from capitalcompass.models import ContratAssuranceVie
from capitalcompass.services.support_service import SupportService


class ContratAssuranceVieService(SupportService):
    modele = ContratAssuranceVie

    def supprimer(self, support_id: int) -> bool:
        contrat = self.obtenir(support_id)
        if contrat is not None and contrat.lignes:
            raise ValueError(
                f"Impossible de supprimer « {contrat.designation} » : il contient encore des lignes."
            )
        return super().supprimer(support_id)

    def _remplir(
        self, contrat: ContratAssuranceVie, designation: str, date_ouverture: date | None
    ) -> None:
        designation = self._valider_designation(designation)
        if date_ouverture is not None and date_ouverture > date.today():
            raise ValueError("La date d'ouverture ne peut pas être dans le futur.")

        contrat.designation = designation
        contrat.date_ouverture = date_ouverture