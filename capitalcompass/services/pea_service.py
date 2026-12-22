from dataclasses import dataclass
from datetime import date, datetime

from sqlalchemy.orm import Session

from capitalcompass.models import PositionPea
from capitalcompass.services.cours_service import CoursService
from capitalcompass.services.parametre_service import PEA_DATE_OUVERTURE, ParametreService
from capitalcompass.services.support_service import SupportService


@dataclass
class OuverturePea:
    date_ouverture: date | None

    @property
    def date_cinq_ans(self) -> date | None:
        if self.date_ouverture is None:
            return None
        try:
            return self.date_ouverture.replace(year=self.date_ouverture.year + 5)
        except ValueError:
            return self.date_ouverture.replace(year=self.date_ouverture.year + 5, day=28)

    @property
    def cinq_ans_atteints(self) -> bool | None:
        if self.date_cinq_ans is None:
            return None
        return date.today() >= self.date_cinq_ans

    @property
    def anciennete_mois(self) -> int | None:
        if self.date_ouverture is None:
            return None
        aujourd_hui = date.today()
        mois = (aujourd_hui.year - self.date_ouverture.year) * 12 + (
            aujourd_hui.month - self.date_ouverture.month
        )
        if aujourd_hui.day < self.date_ouverture.day:
            mois -= 1
        return max(mois, 0)


class PeaService(SupportService):
    modele = PositionPea

    def __init__(self, session: Session, cours_service: CoursService | None = None):
        super().__init__(session)
        self.cours_service = cours_service or CoursService()
        self.parametres = ParametreService(session)

    def actualiser_cours(self) -> list[str]:
        positions = self.lister()
        cours = self.cours_service.cours_par_ticker([p.ticker for p in positions])
        maintenant = datetime.now()
        indisponibles = set()
        for position in positions:
            nouveau_cours = cours[position.ticker]
            if nouveau_cours is None:
                indisponibles.add(position.ticker)
                continue
            position.cours = nouveau_cours
            position.date_cours = maintenant
        self.session.commit()
        return sorted(indisponibles)

    def ouverture(self) -> OuverturePea:
        texte = self.parametres.obtenir_texte(PEA_DATE_OUVERTURE)
        return OuverturePea(date.fromisoformat(texte) if texte else None)

    def definir_date_ouverture(self, date_ouverture: date | None) -> None:
        if date_ouverture is not None and date_ouverture > date.today():
            raise ValueError("La date d'ouverture ne peut pas être dans le futur.")
        self.parametres.definir_texte(
            PEA_DATE_OUVERTURE, date_ouverture.isoformat() if date_ouverture else None
        )

    def _remplir(
        self,
        position: PositionPea,
        designation: str,
        ticker: str,
        quantite: float,
        pru: float,
        cours: float | None,
    ) -> None:
        designation = self._valider_designation(designation)
        ticker = ticker.strip().upper()
        if not ticker:
            raise ValueError("Le ticker ne peut pas être vide.")
        if quantite <= 0:
            raise ValueError("La quantité doit être supérieure à 0.")
        if pru < 0:
            raise ValueError("Le PRU ne peut pas être négatif.")
        if cours is not None and cours < 0:
            raise ValueError("Le cours ne peut pas être négatif.")

        position.designation = designation
        position.ticker = ticker
        position.quantite = quantite
        position.pru = pru
        if cours is None:
            if position.cours is None:
                position.cours = pru
        elif cours != position.cours:
            position.cours = cours
            position.date_cours = datetime.now()