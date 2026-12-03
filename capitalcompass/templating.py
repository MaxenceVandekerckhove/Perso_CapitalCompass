from pathlib import Path

from fastapi.templating import Jinja2Templates
from urllib.parse import urlencode

DOSSIER_TEMPLATES = Path(__file__).resolve().parent / "templates"

templates = Jinja2Templates(directory=DOSSIER_TEMPLATES)


def euro(valeur: float) -> str:
    texte = f"{valeur:,.2f}"  # 12,345.67
    texte = texte.replace(",", "\u202f").replace(".", ",")  # 12 345,67
    return f"{texte}\u00a0€"


templates.env.filters["euro"] = euro

def url_avec_erreur(url: str, message: str) -> str:
    return f"{url}?{urlencode({'erreur': message})}"

def pourcent(valeur: float) -> str:
    return f"{valeur:.1f}".replace(".", ",") + "\u00a0%"


templates.env.filters["pourcent"] = pourcent