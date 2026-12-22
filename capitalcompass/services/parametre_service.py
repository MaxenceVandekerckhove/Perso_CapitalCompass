from sqlalchemy.orm import Session

from capitalcompass.models import Parametre

MARGE_DEPENSE = "marge_depense_mensuelle"
PEA_DATE_OUVERTURE = "pea_date_ouverture"

class ParametreService:
    def __init__(self, session: Session):
        self.session = session

    def obtenir_montant(self, cle: str, defaut: float = 0.0) -> float:
        parametre = self.session.get(Parametre, cle)
        return float(parametre.valeur) if parametre else defaut

    def definir_montant(self, cle: str, montant: float) -> None:
        parametre = self.session.get(Parametre, cle)
        if parametre is None:
            self.session.add(Parametre(cle=cle, valeur=str(montant)))
        else:
            parametre.valeur = str(montant)
        self.session.commit()

    def obtenir_texte(self, cle: str) -> str | None:
        parametre = self.session.get(Parametre, cle)
        return parametre.valeur if parametre else None

    def definir_texte(self, cle: str, valeur: str | None) -> None:
        parametre = self.session.get(Parametre, cle)
        if valeur is None:
            if parametre is not None:
                self.session.delete(parametre)
        elif parametre is None:
            self.session.add(Parametre(cle=cle, valeur=valeur))
        else:
            parametre.valeur = valeur
        self.session.commit()