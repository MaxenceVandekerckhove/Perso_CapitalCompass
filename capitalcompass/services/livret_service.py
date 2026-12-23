from capitalcompass.models import Livret
from capitalcompass.services.objectif_service import ObjectifService
from capitalcompass.services.support_service import SupportService


class LivretService(SupportService):
    modele = Livret

    def supprimer(self, support_id: int) -> bool:
        supprime = super().supprimer(support_id)
        if supprime:
            ObjectifService(self.session).detacher_support(f"livret:{support_id}")
        return supprime

    def totaux(self) -> dict[str, float | None]:
        totaux = super().totaux()
        totaux["rendement_estime"] = sum(livret.rendement_estime for livret in self.lister())
        return totaux

    def _remplir(
        self,
        livret: Livret,
        designation: str,
        montant_investi: float,
        montant_actuel: float,
        montant_maximum: float,
        taux: float,
    ) -> None:
        designation = self._valider_designation(designation)
        if montant_investi < 0:
            raise ValueError("Le montant investi ne peut pas être négatif.")
        if montant_actuel < 0:
            raise ValueError("Le montant total ne peut pas être négatif.")
        if montant_maximum <= 0:
            raise ValueError("Le montant maximum doit être supérieur à 0.")
        if taux < 0:
            raise ValueError("Le taux ne peut pas être négatif.")

        livret.designation = designation
        livret.montant_investi = montant_investi
        livret.montant_actuel = montant_actuel
        livret.montant_maximum = montant_maximum
        livret.taux = taux