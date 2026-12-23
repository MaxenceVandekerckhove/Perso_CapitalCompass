from sqlalchemy.orm import Mapped, mapped_column

from capitalcompass.database import Base

HORIZONS = {
    "court": "Court terme (1 à 3 ans)",
    "moyen": "Moyen terme (3 à 7 ans)",
    "long": "Long terme (plus de 7 ans)",
}

# De la plus faible à la plus forte : l'ordre sert au tri de la page
PRIORITES = {
    "faible": "Faible",
    "moyenne": "Moyenne",
    "elevee": "Élevée",
    "extreme": "Extrême",
}


class Objectif(Base):
    __tablename__ = "objectifs"

    id: Mapped[int] = mapped_column(primary_key=True)
    designation: Mapped[str]
    horizon: Mapped[str]
    montant_cible: Mapped[float]
    # Code du support : "livret:3", "assurance_vie:2", "pea" ou "crypto" (vide = à choisir)
    support: Mapped[str]
    priorite: Mapped[str]
    # Un point par ligne
    benefices: Mapped[str] = mapped_column(default="")
    risques: Mapped[str] = mapped_column(default="")
    qualite: Mapped[str] = mapped_column(default="")

    @property
    def horizon_libelle(self) -> str:
        return HORIZONS.get(self.horizon, self.horizon)

    @property
    def priorite_libelle(self) -> str:
        return PRIORITES.get(self.priorite, self.priorite)
