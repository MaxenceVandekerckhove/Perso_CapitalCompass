from sqlalchemy import select
from sqlalchemy.orm import Session

from capitalcompass.models.support import Support


class SupportService:

    modele: type[Support]

    def __init__(self, session: Session):
        self.session = session

    def lister(self) -> list[Support]:
        supports = self.session.scalars(select(self.modele)).all()
        return sorted(supports, key=lambda s: (-s.montant_actuel, s.designation.lower()))

    def obtenir(self, support_id: int) -> Support | None:
        return self.session.get(self.modele, support_id)

    def ajouter(self, **champs) -> Support:
        support = self.modele()
        self._remplir(support, **champs)
        self.session.add(support)
        self.session.commit()
        return support

    def modifier(self, support_id: int, **champs) -> Support | None:
        support = self.obtenir(support_id)
        if support is None:
            return None
        self._remplir(support, **champs)
        self.session.commit()
        return support

    def supprimer(self, support_id: int) -> bool:
        support = self.obtenir(support_id)
        if support is None:
            return False
        self.session.delete(support)
        self.session.commit()
        return True

    def totaux(self) -> dict[str, float | None]:
        supports = self.lister()
        investi = sum(support.montant_investi for support in supports)
        actuel = sum(support.montant_actuel for support in supports)
        benefices = actuel - investi
        return {
            "investi": investi,
            "actuel": actuel,
            "benefices": benefices,
            "benefices_pct": (benefices / investi * 100) if investi > 0 else None,
        }

    def _remplir(self, support: Support, **champs) -> None:
        raise NotImplementedError("Chaque service de support doit définir _remplir")

    @staticmethod
    def _valider_designation(designation: str) -> str:
        designation = designation.strip()
        if not designation:
            raise ValueError("La désignation ne peut pas être vide.")
        return designation