from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from capitalcompass.database import get_db
from capitalcompass.models.categorie import TYPE_REVENU
from capitalcompass.models.revenu import PERIODICITES
from capitalcompass.services.categorie_service import CategorieService
from capitalcompass.services.revenu_service import RevenuService
from capitalcompass.templating import templates, url_avec_erreur

router = APIRouter(prefix="/revenus")


@router.get("")
def page_revenus(
    request: Request, erreur: str | None = None, db: Session = Depends(get_db)
):
    service = RevenuService(db)
    return templates.TemplateResponse(
        request,
        "revenus.html",
        {
            "revenus": service.lister(),
            "totaux": service.totaux(),
            "categories": CategorieService(db).lister(TYPE_REVENU),
            "periodicites": PERIODICITES,
            "erreur": erreur,
        },
    )


@router.post("")
def creer_revenu(
    designation: str = Form(...),
    categorie_id: int = Form(...),
    montant: float = Form(...),
    periodicite: str = Form(...),
    db: Session = Depends(get_db),
):
    try:
        RevenuService(db).ajouter(designation, categorie_id, montant, periodicite)
    except ValueError as erreur:
        return RedirectResponse(url_avec_erreur("/revenus", str(erreur)), status_code=303)
    return RedirectResponse("/revenus", status_code=303)


@router.get("/{revenu_id}/modifier")
def page_modifier(
    revenu_id: int,
    request: Request,
    erreur: str | None = None,
    db: Session = Depends(get_db),
):
    revenu = RevenuService(db).obtenir(revenu_id)
    if revenu is None:
        raise HTTPException(status_code=404, detail="Revenu introuvable")
    return templates.TemplateResponse(
        request,
        "revenu_modifier.html",
        {
            "revenu": revenu,
            "categories": CategorieService(db).lister(TYPE_REVENU),
            "periodicites": PERIODICITES,
            "erreur": erreur,
        },
    )


@router.post("/{revenu_id}/modifier")
def modifier_revenu(
    revenu_id: int,
    designation: str = Form(...),
    categorie_id: int = Form(...),
    montant: float = Form(...),
    periodicite: str = Form(...),
    db: Session = Depends(get_db),
):
    try:
        revenu = RevenuService(db).modifier(
            revenu_id, designation, categorie_id, montant, periodicite
        )
    except ValueError as erreur:
        return RedirectResponse(
            url_avec_erreur(f"/revenus/{revenu_id}/modifier", str(erreur)), status_code=303
        )
    if revenu is None:
        raise HTTPException(status_code=404, detail="Revenu introuvable")
    return RedirectResponse("/revenus", status_code=303)


@router.post("/{revenu_id}/supprimer")
def supprimer_revenu(revenu_id: int, db: Session = Depends(get_db)):
    RevenuService(db).supprimer(revenu_id)
    return RedirectResponse("/revenus", status_code=303)