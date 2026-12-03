from sqlalchemy import select
from sqlalchemy.orm import Session

from capitalcompass.models import Categorie
from capitalcompass.models.ligne_budget import PERIODICITES, LigneBudget


class LigneBudgetService:
    """Logique commune aux revenus et aux dépenses.

    Les classes filles indiquent seulement sur quel modèle elles travaillent
    (attribut `modele`) et quel type de catégories elles utilisent.
    """

    modele: type[LigneBudget]
    type_categorie: str

    def __init__(self, session: Session):
        self.session = session

    def lister(self) -> list[LigneBudget]:
        """Lignes triées du montant mensuel le plus élevé au plus faible."""
        lignes = self.session.scalars(select(self.modele)).all()
        return sorted(
            lignes, key=lambda ligne: (-ligne.montant_mensuel, ligne.designation.lower())
        )

    def lister_avec_parts(self) -> list[tuple[LigneBudget, float]]:
        """Chaque ligne avec sa part (en %) du total mensuel."""
        lignes = self.lister()
        total = sum(ligne.montant_mensuel for ligne in lignes)
        return [
            (ligne, (ligne.montant_mensuel / total * 100) if total else 0.0)
            for ligne in lignes
        ]

    def repartition_par_categorie(self) -> list[dict]:
        """Totaux et part (en %) de chaque catégorie, de la plus lourde à la plus légère."""
        lignes = self.lister()
        total = sum(ligne.montant_mensuel for ligne in lignes)
        cumuls: dict[str, dict[str, float]] = {}
        for ligne in lignes:
            cumul = cumuls.setdefault(ligne.categorie.nom, {"mensuel": 0.0, "annuel": 0.0})
            cumul["mensuel"] += ligne.montant_mensuel
            cumul["annuel"] += ligne.montant_annuel
        repartition = [
            {
                "nom": nom,
                "mensuel": cumul["mensuel"],
                "annuel": cumul["annuel"],
                "part": (cumul["mensuel"] / total * 100) if total else 0.0,
            }
            for nom, cumul in cumuls.items()
        ]
        return sorted(repartition, key=lambda categorie: -categorie["mensuel"])

    def obtenir(self, ligne_id: int) -> LigneBudget | None:
        return self.session.get(self.modele, ligne_id)

    def ajouter(
        self, designation: str, categorie_id: int, montant: float, periodicite: str
    ) -> LigneBudget:
        ligne = self.modele()
        self._remplir(ligne, designation, categorie_id, montant, periodicite)
        self.session.add(ligne)
        self.session.commit()
        return ligne

    def modifier(
        self,
        ligne_id: int,
        designation: str,
        categorie_id: int,
        montant: float,
        periodicite: str,
    ) -> LigneBudget | None:
        ligne = self.obtenir(ligne_id)
        if ligne is None:
            return None
        self._remplir(ligne, designation, categorie_id, montant, periodicite)
        self.session.commit()
        return ligne

    def supprimer(self, ligne_id: int) -> bool:
        ligne = self.obtenir(ligne_id)
        if ligne is None:
            return False
        self.session.delete(ligne)
        self.session.commit()
        return True

    def totaux(self) -> dict[str, float]:
        lignes = self.lister()
        annuel = sum(ligne.montant_annuel for ligne in lignes)
        return {
            "mensuel": sum(ligne.montant_mensuel for ligne in lignes),
            "annuel": annuel,
            "5_ans": annuel * 5,
            "10_ans": annuel * 10,
        }

    def _remplir(
        self,
        ligne: LigneBudget,
        designation: str,
        categorie_id: int,
        montant: float,
        periodicite: str,
    ) -> None:
        designation = designation.strip()
        if not designation:
            raise ValueError("La désignation ne peut pas être vide.")
        if montant < 0:
            raise ValueError("Le montant ne peut pas être négatif.")
        if periodicite not in PERIODICITES:
            raise ValueError("Périodicité invalide.")
        categorie = self.session.get(Categorie, categorie_id)
        if categorie is None or categorie.type != self.type_categorie:
            raise ValueError("Choisis une catégorie valide.")

        ligne.designation = designation
        ligne.categorie = categorie
        ligne.montant = montant
        ligne.periodicite = periodicite