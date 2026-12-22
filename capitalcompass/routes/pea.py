from datetime import date

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from capitalcompass.database import get_db
from capitalcompass.services.pea_service import PeaService
from capitalcompass.templating import templates, url_avec_erreur
from capitalcompass.couleurs import PALETTE

URL = "/pea"
router = APIRouter(prefix=URL)


def lire_date(valeur: str) -> date | None:
    valeur = valeur.strip()
    return date.fromisoformat(valeur) if valeur else None


def lire_decimal(valeur: str) -> float | None:
    valeur = valeur.strip().replace(",", ".")
    return float(valeur) if valeur else None

def donnees_graphiques(positions) -> list[dict]:
    total = sum(position.montant_actuel for position in positions)
    return [
        {
            "nom": position.designation,
            "ticker": position.ticker,
            "actuel": position.montant_actuel,
            "part": (position.montant_actuel / total * 100) if total else 0.0,
            "benefices": position.benefices,
            "couleur": PALETTE[rang % len(PALETTE)],
        }
        for rang, position in enumerate(positions)
    ]

@router.get("")
def page_pea(
    request: Request, erreur: str | None = None, db: Session = Depends(get_db)
):
    service = PeaService(db)
    positions = service.lister()
    return templates.TemplateResponse(
        request,
        "pea.html",
        {
            "positions": positions,
            "totaux": service.totaux(),
            "ouverture": service.ouverture(),
            "graphiques": donnees_graphiques(positions),
            "erreur": erreur,
        },
    )

@router.post("/ouverture")
def definir_ouverture(date_ouverture: str = Form(""), db: Session = Depends(get_db)):
    try:
        PeaService(db).definir_date_ouverture(lire_date(date_ouverture))
    except ValueError as erreur:
        return RedirectResponse(url_avec_erreur(URL, str(erreur)), status_code=303)
    return RedirectResponse(URL, status_code=303)


@router.post("/actualiser")
def actualiser_cours(db: Session = Depends(get_db)):
    indisponibles = PeaService(db).actualiser_cours()
    if indisponibles:
        message = (
            "Cours indisponible pour : " + ", ".join(indisponibles)
            + " (ticker inconnu ou source injoignable). Les autres lignes sont à jour."
        )
        return RedirectResponse(url_avec_erreur(URL, message), status_code=303)
    return RedirectResponse(URL, status_code=303)


@router.post("")
def creer_position(
    designation: str = Form(...),
    ticker: str = Form(...),
    quantite: float = Form(...),
    pru: float = Form(...),
    cours: str = Form(""),
    db: Session = Depends(get_db),
):
    try:
        PeaService(db).ajouter(
            designation=designation,
            ticker=ticker,
            quantite=quantite,
            pru=pru,
            cours=lire_decimal(cours),
        )
    except ValueError as erreur:
        return RedirectResponse(url_avec_erreur(URL, str(erreur)), status_code=303)
    return RedirectResponse(URL, status_code=303)


@router.get("/{position_id}/modifier")
def page_modifier_position(
    position_id: int,
    request: Request,
    erreur: str | None = None,
    db: Session = Depends(get_db),
):
    position = PeaService(db).obtenir(position_id)
    if position is None:
        raise HTTPException(status_code=404, detail="Position introuvable")
    return templates.TemplateResponse(
        request, "pea_modifier.html", {"position": position, "erreur": erreur}
    )


@router.post("/{position_id}/modifier")
def modifier_position(
    position_id: int,
    designation: str = Form(...),
    ticker: str = Form(...),
    quantite: float = Form(...),
    pru: float = Form(...),
    cours: str = Form(""),
    db: Session = Depends(get_db),
):
    try:
        position = PeaService(db).modifier(
            position_id,
            designation=designation,
            ticker=ticker,
            quantite=quantite,
            pru=pru,
            cours=lire_decimal(cours),
        )
    except ValueError as erreur:
        return RedirectResponse(
            url_avec_erreur(f"{URL}/{position_id}/modifier", str(erreur)), status_code=303
        )
    if position is None:
        raise HTTPException(status_code=404, detail="Position introuvable")
    return RedirectResponse(URL, status_code=303)


@router.post("/{position_id}/supprimer")
def supprimer_position(position_id: int, db: Session = Depends(get_db)):
    PeaService(db).supprimer(position_id)
    return RedirectResponse(URL, status_code=303)