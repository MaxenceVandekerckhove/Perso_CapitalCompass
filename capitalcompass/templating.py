from datetime import date
from pathlib import Path
from urllib.parse import urlencode

from fastapi.templating import Jinja2Templates

DOSSIER_TEMPLATES = Path(__file__).resolve().parent / "templates"

templates = Jinja2Templates(directory=DOSSIER_TEMPLATES)


def euro(valeur: float | None) -> str:
    if valeur is None:
        return "—"
    texte = f"{valeur:,.2f}"  # 12,345.67
    texte = texte.replace(",", "\u202f").replace(".", ",")  # 12 345,67
    return f"{texte}\u00a0€"


def pourcent(valeur: float | None, decimales: int = 1) -> str:
    if valeur is None:
        return "—"
    return f"{valeur:.{decimales}f}".replace(".", ",") + "\u00a0%"


def date_fr(valeur: date | None) -> str:
    return valeur.strftime("%d/%m/%Y") if valeur else "—"


def anciennete(mois: int | None) -> str:
    if mois is None:
        return "—"
    annees, reste = divmod(mois, 12)
    parties = []
    if annees:
        parties.append(f"{annees} an" + ("s" if annees > 1 else ""))
    if reste or not annees:
        parties.append(f"{reste} mois")
    return " ".join(parties)

def nombre(valeur: float | None, decimales: int = 4) -> str:
    if valeur is None:
        return "—"
    texte = f"{valeur:,.{decimales}f}".rstrip("0").rstrip(".")
    return texte.replace(",", "\u202f").replace(".", ",")

def euro_precis(valeur: float | None) -> str:
    if valeur is None:
        return "—"
    if valeur == 0 or abs(valeur) >= 1:
        return euro(valeur)
    if abs(valeur) >= 0.01:
        decimales = 4
    elif abs(valeur) >= 0.0001:
        decimales = 6
    else:
        decimales = 8
    return f"{valeur:.{decimales}f}".replace(".", ",") + "\u202f€"

def url_avec_erreur(url: str, message: str) -> str:
    return f"{url}?{urlencode({'erreur': message})}"


templates.env.filters["euro"] = euro
templates.env.filters["pourcent"] = pourcent
templates.env.filters["date_fr"] = date_fr
templates.env.filters["anciennete"] = anciennete
templates.env.filters["nombre"] = nombre
templates.env.filters["euro_precis"] = euro_precis