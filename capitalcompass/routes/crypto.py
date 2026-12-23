from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from capitalcompass.couleurs import PALETTE
from capitalcompass.database import get_db
from capitalcompass.routes.pea import lire_decimal
from capitalcompass.services.crypto_service import CryptoService
from capitalcompass.templating import templates, url_avec_erreur

URL = "/crypto"
router = APIRouter(prefix=URL)


def donnees_graphiques(positions) -> list[dict]:
    total = sum(position.montant_actuel for position in positions)
    return [
        {
            "nom": position.designation,
            "identifiant": position.identifiant,
            "actuel": position.montant_actuel,
            "part": (position.montant_actuel / total * 100) if total else 0.0,
            "benefices": position.benefices,
            "couleur": PALETTE[rang % len(PALETTE)],
        }
        for rang, position in enumerate(positions)
    ]


@router.get("")
def page_crypto(
    request: Request, erreur: str | None = None, db: Session = Depends(get_db)
):
    service = CryptoService(db)
    positions = service.lister()
    return templates.TemplateResponse(
        request,
        "crypto.html",
        {
            "positions": positions,
            "totaux": service.totaux(),
            "graphiques": donnees_graphiques(positions),
            "erreur": erreur,
        },
    )


@router.post("/actualiser")
def actualiser_cours(db: Session = Depends(get_db)):
    indisponibles = CryptoService(db).actualiser_cours()
    if indisponibles:
        message = (
            "Cours indisponible pour : " + ", ".join(indisponibles)
            + " (identifiant inconnu, limite d'appels atteinte ou source injoignable)."
        )
        return RedirectResponse(url_avec_erreur(URL, message), status_code=303)
    return RedirectResponse(URL, status_code=303)


@router.post("")
def creer_position(
    designation: str = Form(...),
    identifiant: str = Form(...),
    quantite: float = Form(...),
    investi: float = Form(...),
    cours: str = Form(""),
    db: Session = Depends(get_db),
):
    try:
        CryptoService(db).ajouter(
            designation=designation,
            identifiant=identifiant,
            quantite=quantite,
            investi=investi,
            cours=lire_decimal(cours),
        )
    except ValueError as erreur:
        return RedirectResponse(url_avec_erreur(URL, str(erreur)), status_code=303)
    return RedirectResponse(URL, status_code=303)


@router.get("/{position_id}/achat")
def page_achat(
    position_id: int,
    request: Request,
    erreur: str | None = None,
    db: Session = Depends(get_db),
):
    position = CryptoService(db).obtenir(position_id)
    if position is None:
        raise HTTPException(status_code=404, detail="Position introuvable")
    return templates.TemplateResponse(
        request, "crypto_achat.html", {"position": position, "erreur": erreur}
    )


@router.post("/{position_id}/achat")
def ajouter_achat(
    position_id: int,
    montant: float = Form(...),
    quantite: float = Form(...),
    db: Session = Depends(get_db),
):
    try:
        position = CryptoService(db).ajouter_achat(position_id, montant, quantite)
    except ValueError as erreur:
        return RedirectResponse(
            url_avec_erreur(f"{URL}/{position_id}/achat", str(erreur)), status_code=303
        )
    if position is None:
        raise HTTPException(status_code=404, detail="Position introuvable")
    return RedirectResponse(URL, status_code=303)


@router.get("/{position_id}/modifier")
def page_modifier_position(
    position_id: int,
    request: Request,
    erreur: str | None = None,
    db: Session = Depends(get_db),
):
    position = CryptoService(db).obtenir(position_id)
    if position is None:
        raise HTTPException(status_code=404, detail="Position introuvable")
    return templates.TemplateResponse(
        request, "crypto_modifier.html", {"position": position, "erreur": erreur}
    )


@router.post("/{position_id}/modifier")
def modifier_position(
    position_id: int,
    designation: str = Form(...),
    identifiant: str = Form(...),
    quantite: float = Form(...),
    investi: float = Form(...),
    cours: str = Form(""),
    db: Session = Depends(get_db),
):
    try:
        position = CryptoService(db).modifier(
            position_id,
            designation=designation,
            identifiant=identifiant,
            quantite=quantite,
            investi=investi,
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
    CryptoService(db).supprimer(position_id)
    return RedirectResponse(URL, status_code=303)