from capitalcompass.models import ContratAssuranceVie, LigneAssuranceVie
from capitalcompass.models.ligne_assurance_vie import TYPES_SUPPORT
from capitalcompass.services.objectif_service import ObjectifService
from capitalcompass.services.support_service import SupportService


class LigneAssuranceVieService(SupportService):
    modele = LigneAssuranceVie

    def supprimer(self, support_id: int) -> bool:
        supprime = super().supprimer(support_id)
        if supprime:
            ObjectifService(self.session).detacher_support(f"assurance_vie:{support_id}")
        return supprime

    def totaux(self) -> dict[str, float | None]:
        totaux = super().totaux()
        totaux["rendement_estime"] = sum(
            ligne.rendement_estime or 0.0 for ligne in self.lister()
        )
        return totaux

    def repartition_par_type(self) -> list[dict]:
        lignes = self.lister()
        total = sum(ligne.montant_actuel for ligne in lignes)
        cumuls: dict[str, float] = {}
        for ligne in lignes:
            cumuls[ligne.type_support] = cumuls.get(ligne.type_support, 0.0) + ligne.montant_actuel
        repartition = [
            {
                "libelle": TYPES_SUPPORT.get(type_support, type_support),
                "actuel": montant,
                "part": (montant / total * 100) if total else 0.0,
            }
            for type_support, montant in cumuls.items()
        ]
        return sorted(repartition, key=lambda element: -element["actuel"])

    def _remplir(
        self,
        ligne: LigneAssuranceVie,
        designation: str,
        contrat_id: int,
        type_support: str,
        montant_investi: float,
        montant_actuel: float,
        taux: float | None,
    ) -> None:
        designation = self._valider_designation(designation)
        contrat = self.session.get(ContratAssuranceVie, contrat_id)
        if contrat is None:
            raise ValueError("Choisis un contrat valide.")
        if type_support not in TYPES_SUPPORT:
            raise ValueError("Type de support invalide.")
        if montant_investi < 0:
            raise ValueError("Le montant investi ne peut pas être négatif.")
        if montant_actuel < 0:
            raise ValueError("Le montant actuel ne peut pas être négatif.")
        if taux is not None and taux < 0:
            raise ValueError("Le taux ne peut pas être négatif.")

        ligne.designation = designation
        ligne.contrat = contrat
        ligne.type_support = type_support
        ligne.montant_investi = montant_investi
        ligne.montant_actuel = montant_actuel
        ligne.taux = taux