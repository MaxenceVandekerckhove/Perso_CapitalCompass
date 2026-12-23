import re
from datetime import datetime

from sqlalchemy.orm import Session

from capitalcompass.models import PositionCrypto
from capitalcompass.services.cours_crypto_service import CoursCryptoService
from capitalcompass.services.support_service import SupportService


class CryptoService(SupportService):
    modele = PositionCrypto

    def __init__(self, session: Session, cours_service: CoursCryptoService | None = None):
        super().__init__(session)
        self.cours_service = cours_service or CoursCryptoService()

    def actualiser_cours(self) -> list[str]:
        positions = self.lister()
        cours = self.cours_service.cours_par_identifiant([p.identifiant for p in positions])
        maintenant = datetime.now()
        indisponibles = set()
        for position in positions:
            nouveau_cours = cours[position.identifiant]
            if nouveau_cours is None:
                indisponibles.add(position.identifiant)
                continue
            position.cours = nouveau_cours
            position.date_cours = maintenant
        self.session.commit()
        return sorted(indisponibles)

    def ajouter_achat(
        self, position_id: int, montant: float, quantite: float
    ) -> PositionCrypto | None:
        position = self.obtenir(position_id)
        if position is None:
            return None
        if montant <= 0:
            raise ValueError("Le montant de l'achat doit être supérieur à 0.")
        if quantite <= 0:
            raise ValueError("La quantité achetée doit être supérieure à 0.")
        position.investi += montant
        position.quantite += quantite
        self.session.commit()
        return position

    def _remplir(
        self,
        position: PositionCrypto,
        designation: str,
        identifiant: str,
        quantite: float,
        investi: float,
        cours: float | None,
    ) -> None:
        designation = self._valider_designation(designation)
        identifiant = identifiant.strip().lower()
        if not identifiant:
            raise ValueError("L'identifiant CoinGecko ne peut pas être vide.")
        if not re.fullmatch(r"[a-z0-9._-]+", identifiant):
            raise ValueError(
                "L'identifiant CoinGecko ne contient que des lettres, chiffres et tirets (ex. bitcoin)."
            )
        if quantite <= 0:
            raise ValueError("La quantité doit être supérieure à 0.")
        if investi < 0:
            raise ValueError("Le montant investi ne peut pas être négatif.")
        if cours is not None and cours < 0:
            raise ValueError("Le cours ne peut pas être négatif.")

        position.designation = designation
        position.identifiant = identifiant
        position.quantite = quantite
        position.investi = investi
        if cours is None:
            if position.cours is None:
                position.cours = investi / quantite
        elif cours != position.cours:
            position.cours = cours
            position.date_cours = datetime.now()