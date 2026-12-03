from sqlalchemy import select
from sqlalchemy.orm import Session

from capitalcompass.models import Categorie
from capitalcompass.models.categorie import TYPE_DEPENSE, TYPE_REVENU, TYPES_CATEGORIE

CATEGORIES_PAR_DEFAUT = {
    TYPE_REVENU: [
        "Salaire",
        "Primes et bonus",
        "Revenus locatifs",
        "Revenus de placements",
        "Aides et allocations",
        "Autres revenus",
    ],
    TYPE_DEPENSE: [
        "Logement",
        "Alimentation",
        "Transports",
        "Abonnements",
        "Santé",
        "Loisirs",
        "Assurances",
        "Impôts",
        "Autres dépenses",
    ],
}


class CategorieService:
    def __init__(self, session: Session):
        self.session = session

    def lister(self, type_categorie: str) -> list[Categorie]:
        requete = (
            select(Categorie)
            .where(Categorie.type == type_categorie)
            .order_by(Categorie.nom)
        )
        return list(self.session.scalars(requete))

    def obtenir(self, categorie_id: int) -> Categorie | None:
        return self.session.get(Categorie, categorie_id)

    def ajouter(self, nom: str, type_categorie: str) -> Categorie:
        nom = self._valider_nom(nom, type_categorie)
        categorie = Categorie(nom=nom, type=type_categorie)
        self.session.add(categorie)
        self.session.commit()
        return categorie

    def renommer(self, categorie_id: int, nom: str) -> Categorie:
        categorie = self.obtenir(categorie_id)
        if categorie is None:
            raise ValueError("Catégorie introuvable.")
        categorie.nom = self._valider_nom(nom, categorie.type, ignorer_id=categorie_id)
        self.session.commit()
        return categorie

    def supprimer(self, categorie_id: int) -> None:
        categorie = self.obtenir(categorie_id)
        if categorie is None:
            return
        if categorie.est_utilisee:
            raise ValueError(
                f"Impossible de supprimer « {categorie.nom} » : elle est encore utilisée."
            )
        self.session.delete(categorie)
        self.session.commit()

    def initialiser_par_defaut(self) -> None:
        """Au premier lancement, crée une liste de catégories de départ."""
        for type_categorie, noms in CATEGORIES_PAR_DEFAUT.items():
            if not self.lister(type_categorie):
                for nom in noms:
                    self.session.add(Categorie(nom=nom, type=type_categorie))
        self.session.commit()

    def _valider_nom(self, nom: str, type_categorie: str, ignorer_id: int | None = None) -> str:
        nom = nom.strip()
        if not nom:
            raise ValueError("Le nom de la catégorie ne peut pas être vide.")
        if type_categorie not in TYPES_CATEGORIE:
            raise ValueError("Type de catégorie inconnu.")
        for existante in self.lister(type_categorie):
            if existante.id != ignorer_id and existante.nom.lower() == nom.lower():
                raise ValueError(f"La catégorie « {nom} » existe déjà.")
        return nom