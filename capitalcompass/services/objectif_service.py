from dataclasses import dataclass

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from capitalcompass.models import LigneAssuranceVie, Livret, Objectif, PositionCrypto, PositionPea
from capitalcompass.models.objectif import HORIZONS, PRIORITES


@dataclass
class OptionSupport:
    code: str  # valeur enregistrée dans l'objectif
    groupe: str
    libelle: str
    montant: float


@dataclass
class SuiviObjectif:
    """Un objectif et l'argent actuellement présent sur son support."""

    objectif: Objectif
    support: OptionSupport | None

    @property
    def montant_actuel(self) -> float:
        return self.support.montant if self.support else 0.0

    @property
    def progression(self) -> float:
        return self.montant_actuel / self.objectif.montant_cible * 100

    @property
    def reste(self) -> float:
        return max(self.objectif.montant_cible - self.montant_actuel, 0.0)

    @property
    def atteint(self) -> bool:
        return self.montant_actuel >= self.objectif.montant_cible


class ObjectifService:
    def __init__(self, session: Session):
        self.session = session

    def options_support(self) -> list[OptionSupport]:
        """Les supports proposés, avec leur montant actuel."""
        options = [
            OptionSupport(f"livret:{l.id}", "Livrets", l.designation, l.montant_actuel)
            for l in self.session.scalars(select(Livret).order_by(Livret.designation))
        ]
        options += [
            OptionSupport(
                f"assurance_vie:{l.id}",
                "Assurance vie",
                f"{l.contrat.designation} · {l.designation}",
                l.montant_actuel,
            )
            for l in self.session.scalars(
                select(LigneAssuranceVie).order_by(LigneAssuranceVie.designation)
            )
        ]
        for code, libelle, modele in (
            ("pea", "PEA", PositionPea),
            ("crypto", "Cryptomonnaies", PositionCrypto),
        ):
            total = sum(p.montant_actuel for p in self.session.scalars(select(modele)))
            options.append(OptionSupport(code, libelle, libelle, total))
        return options

    def suivis(self) -> list[SuiviObjectif]:
        """Les objectifs, de la priorité la plus forte à la plus faible."""
        supports = {option.code: option for option in self.options_support()}
        rangs = {cle: rang for rang, cle in enumerate(PRIORITES)}
        objectifs = sorted(
            self.session.scalars(select(Objectif)),
            key=lambda o: (-rangs.get(o.priorite, 0), o.designation.lower()),
        )
        return [SuiviObjectif(o, supports.get(o.support)) for o in objectifs]

    def obtenir(self, objectif_id: int) -> Objectif | None:
        return self.session.get(Objectif, objectif_id)

    def ajouter(self, **champs) -> Objectif:
        objectif = Objectif()
        self._remplir(objectif, **champs)
        self.session.add(objectif)
        self.session.commit()
        return objectif

    def modifier(self, objectif_id: int, **champs) -> Objectif | None:
        objectif = self.obtenir(objectif_id)
        if objectif is None:
            return None
        self._remplir(objectif, **champs)
        self.session.commit()
        return objectif

    def supprimer(self, objectif_id: int) -> None:
        objectif = self.obtenir(objectif_id)
        if objectif is not None:
            self.session.delete(objectif)
            self.session.commit()

    def detacher_support(self, code: str) -> None:
        """À appeler quand un support est supprimé : SQLite peut réattribuer son numéro."""
        self.session.execute(update(Objectif).where(Objectif.support == code).values(support=""))
        self.session.commit()

    def _remplir(
        self,
        objectif: Objectif,
        designation: str,
        horizon: str,
        montant_cible: float,
        support: str,
        priorite: str,
        benefices: str,
        risques: str,
        qualite: str,
    ) -> None:
        designation = designation.strip()
        if not designation:
            raise ValueError("La définition de l'objectif ne peut pas être vide.")
        if horizon not in HORIZONS:
            raise ValueError("Horizon invalide.")
        if montant_cible <= 0:
            raise ValueError("Le montant cible doit être supérieur à 0.")
        if support not in {option.code for option in self.options_support()}:
            raise ValueError("Choisis un support valide.")
        if priorite not in PRIORITES:
            raise ValueError("Priorité invalide.")

        objectif.designation = designation
        objectif.horizon = horizon
        objectif.montant_cible = montant_cible
        objectif.support = support
        objectif.priorite = priorite
        objectif.benefices = self._nettoyer_points(benefices)
        objectif.risques = self._nettoyer_points(risques)
        objectif.qualite = self._nettoyer_points(qualite)

    @staticmethod
    def _nettoyer_points(texte: str) -> str:
        """Un point par ligne, sans ligne vide ni puce saisie à la main."""
        points = (ligne.strip().lstrip("-•*").strip() for ligne in texte.splitlines())
        return "\n".join(point for point in points if point)
