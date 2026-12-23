from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from capitalcompass.database import get_db
from capitalcompass.models.objectif import HORIZONS, PRIORITES
from capitalcompass.services.objectif_service import ObjectifService
from capitalcompass.templating import templates, url_avec_erreur

URL = "/objectifs"

router = APIRouter(prefix=URL)


def champs_formulaire(
    designation: str = Form(...),
    horizon: str = Form(...),
    montant_cible: float = Form(...),
    support: str = Form(...),
    priorite: str = Form(...),
    benefices: str = Form(""),
    risques: str = Form(""),
    qualite: str = Form(""),
) -> dict:
    """Les champs communs à l'ajout et à la modification."""
    return {
        "designation": designation,
        "horizon": horizon,
        "montant_cible": montant_cible,
        "support": support,
        "priorite": priorite,
        "benefices": benefices,
        "risques": risques,
        "qualite": qualite,
    }


def contexte_formulaire(service: ObjectifService) -> dict:
    return {
        "horizons": HORIZONS,
        "priorites": PRIORITES,
        "supports": service.options_support(),
    }


@router.get("")
def page_objectifs(
    request: Request, erreur: str | None = None, db: Session = Depends(get_db)
):
    service = ObjectifService(db)
    return templates.TemplateResponse(
        request,
        "objectifs.html",
        {"suivis": service.suivis(), "erreur": erreur, **contexte_formulaire(service)},
    )


@router.post("")
def creer_objectif(champs: dict = Depends(champs_formulaire), db: Session = Depends(get_db)):
    try:
        ObjectifService(db).ajouter(**champs)
    except ValueError as erreur:
        return RedirectResponse(url_avec_erreur(URL, str(erreur)), status_code=303)
    return RedirectResponse(URL, status_code=303)


@router.get("/{objectif_id}/modifier")
def page_modifier(
    objectif_id: int,
    request: Request,
    erreur: str | None = None,
    db: Session = Depends(get_db),
):
    service = ObjectifService(db)
    objectif = service.obtenir(objectif_id)
    if objectif is None:
        raise HTTPException(status_code=404, detail="Objectif introuvable")
    return templates.TemplateResponse(
        request,
        "objectif_modifier.html",
        {"objectif": objectif, "erreur": erreur, **contexte_formulaire(service)},
    )


@router.post("/{objectif_id}/modifier")
def modifier_objectif(
    objectif_id: int,
    champs: dict = Depends(champs_formulaire),
    db: Session = Depends(get_db),
):
    try:
        objectif = ObjectifService(db).modifier(objectif_id, **champs)
    except ValueError as erreur:
        return RedirectResponse(
            url_avec_erreur(f"{URL}/{objectif_id}/modifier", str(erreur)), status_code=303
        )
    if objectif is None:
        raise HTTPException(status_code=404, detail="Objectif introuvable")
    return RedirectResponse(URL, status_code=303)


@router.post("/{objectif_id}/supprimer")
def supprimer_objectif(objectif_id: int, db: Session = Depends(get_db)):
    ObjectifService(db).supprimer(objectif_id)
    return RedirectResponse(URL, status_code=303)
