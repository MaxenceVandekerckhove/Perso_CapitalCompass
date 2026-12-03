from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from capitalcompass.database import get_db
from capitalcompass.models.categorie import TYPES_CATEGORIE
from capitalcompass.services.categorie_service import CategorieService
from capitalcompass.templating import templates, url_avec_erreur

router = APIRouter(prefix="/categories")


@router.get("")
def page_categories(
    request: Request, erreur: str | None = None, db: Session = Depends(get_db)
):
    service = CategorieService(db)
    groupes = [
        {"type": type_categorie, "titre": titre, "categories": service.lister(type_categorie)}
        for type_categorie, titre in TYPES_CATEGORIE.items()
    ]
    return templates.TemplateResponse(
        request, "categories.html", {"groupes": groupes, "erreur": erreur}
    )


@router.post("")
def creer_categorie(
    nom: str = Form(...), type_categorie: str = Form(...), db: Session = Depends(get_db)
):
    try:
        CategorieService(db).ajouter(nom, type_categorie)
    except ValueError as erreur:
        return RedirectResponse(url_avec_erreur("/categories", str(erreur)), status_code=303)
    return RedirectResponse("/categories", status_code=303)


@router.post("/{categorie_id}/renommer")
def renommer_categorie(
    categorie_id: int, nom: str = Form(...), db: Session = Depends(get_db)
):
    try:
        CategorieService(db).renommer(categorie_id, nom)
    except ValueError as erreur:
        return RedirectResponse(url_avec_erreur("/categories", str(erreur)), status_code=303)
    return RedirectResponse("/categories", status_code=303)


@router.post("/{categorie_id}/supprimer")
def supprimer_categorie(categorie_id: int, db: Session = Depends(get_db)):
    try:
        CategorieService(db).supprimer(categorie_id)
    except ValueError as erreur:
        return RedirectResponse(url_avec_erreur("/categories", str(erreur)), status_code=303)
    return RedirectResponse("/categories", status_code=303)