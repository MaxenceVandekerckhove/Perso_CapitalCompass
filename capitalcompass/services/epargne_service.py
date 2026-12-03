from dataclasses import dataclass

from sqlalchemy.orm import Session

from capitalcompass.services.depense_service import DepenseService
from capitalcompass.services.parametre_service import MARGE_DEPENSE, ParametreService
from capitalcompass.services.revenu_service import RevenuService


@dataclass
class SyntheseEpargne:

    revenus: dict[str, float]
    depenses: dict[str, float]
    epargne: dict[str, float]  # épargne réelle : revenus - dépenses
    marge: dict[str, float]  # marge de dépense, sur chaque période
    epargne_marge_haute: dict[str, float]  # épargne si les dépenses augmentent de la marge
    taux_epargne: float | None  # % des revenus mensuels épargné (None sans revenu)
    part_depenses: float | None  # % des revenus mensuels consacré aux dépenses

    @property
    def marge_couverte(self) -> bool:
        return self.epargne_marge_haute["mensuel"] >= 0


class EpargneService:

    def __init__(self, session: Session):
        self.revenus = RevenuService(session)
        self.depenses = DepenseService(session)
        self.parametres = ParametreService(session)

    def synthese(self) -> SyntheseEpargne:
        revenus = self.revenus.totaux()
        depenses = self.depenses.totaux()
        epargne = {periode: revenus[periode] - depenses[periode] for periode in revenus}

        marge_mensuelle = self.marge_mensuelle()
        marge = {
            "mensuel": marge_mensuelle,
            "annuel": marge_mensuelle * 12,
            "5_ans": marge_mensuelle * 12 * 5,
            "10_ans": marge_mensuelle * 12 * 10,
        }
        epargne_marge_haute = {periode: epargne[periode] - marge[periode] for periode in epargne}

        if revenus["mensuel"] > 0:
            taux_epargne = epargne["mensuel"] / revenus["mensuel"] * 100
            part_depenses = depenses["mensuel"] / revenus["mensuel"] * 100
        else:
            taux_epargne = part_depenses = None

        return SyntheseEpargne(
            revenus,
            depenses,
            epargne,
            marge,
            epargne_marge_haute,
            taux_epargne,
            part_depenses,
        )

    def epargne_mensuelle(self) -> float:
        """Montant à investir chaque mois (servira à l'onglet Stratégie)."""
        return self.synthese().epargne["mensuel"]

    def marge_mensuelle(self) -> float:
        return self.parametres.obtenir_montant(MARGE_DEPENSE)

    def definir_marge_mensuelle(self, montant: float) -> None:
        if montant < 0:
            raise ValueError("La marge de dépense ne peut pas être négative.")
        self.parametres.definir_montant(MARGE_DEPENSE, montant)