from sqlalchemy.orm import Mapped, mapped_column

from capitalcompass.database import Base


class Parametre(Base):

    __tablename__ = "parametres"

    cle: Mapped[str] = mapped_column(primary_key=True)
    valeur: Mapped[str]