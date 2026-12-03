from sqlalchemy import select
from sqlalchemy.orm import Session

from capitalcompass.models import Categorie, Revenu
from capitalcompass.models.categorie import TYPE_REVENU
from capitalcompass.models.revenu import PERIODICITES


class RevenuService:
    def __init__(self, session: Session):
        self.session = session

    def lister(self) -> list[Revenu]:
        revenus = self.session.scalars(select(Revenu)).all()
        return sorted(
            revenus,
            key=lambda r: (r.categorie.nom.lower(), r.designation.lower()),
        )

    def obtenir(self, revenu_id: int) -> Revenu | None:
        return self.session.get(Revenu, revenu_id)

    def ajouter(
        self, designation: str, categorie_id: int, montant: float, periodicite: str
    ) -> Revenu:
        revenu = Revenu()
        self._remplir(revenu, designation, categorie_id, montant, periodicite)
        self.session.add(revenu)
        self.session.commit()
        return revenu

    def modifier(
        self,
        revenu_id: int,
        designation: str,
        categorie_id: int,
        montant: float,
        periodicite: str,
    ) -> Revenu | None:
        revenu = self.obtenir(revenu_id)
        if revenu is None:
            return None
        self._remplir(revenu, designation, categorie_id, montant, periodicite)
        self.session.commit()
        return revenu

    def supprimer(self, revenu_id: int) -> bool:
        revenu = self.obtenir(revenu_id)
        if revenu is None:
            return False
        self.session.delete(revenu)
        self.session.commit()
        return True

    def totaux(self) -> dict[str, float]:
        revenus = self.lister()
        annuel = sum(revenu.montant_annuel for revenu in revenus)
        return {
            "mensuel": sum(revenu.montant_mensuel for revenu in revenus),
            "annuel": annuel,
            "5_ans": annuel * 5,
            "10_ans": annuel * 10,
        }

    def _remplir(
        self,
        revenu: Revenu,
        designation: str,
        categorie_id: int,
        montant: float,
        periodicite: str,
    ) -> None:
        """Vérifie les valeurs, puis les copie dans le revenu (création et modification)."""
        designation = designation.strip()
        if not designation:
            raise ValueError("La désignation ne peut pas être vide.")
        if montant < 0:
            raise ValueError("Le montant ne peut pas être négatif.")
        if periodicite not in PERIODICITES:
            raise ValueError("Périodicité invalide.")
        categorie = self.session.get(Categorie, categorie_id)
        if categorie is None or categorie.type != TYPE_REVENU:
            raise ValueError("Choisis une catégorie de revenus valide.")

        revenu.designation = designation
        revenu.categorie = categorie
        revenu.montant = montant
        revenu.periodicite = periodicite