from dataclasses import dataclass

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from capitalcompass.database import get_db
from capitalcompass.models.ligne_budget import PERIODICITES
from capitalcompass.services.categorie_service import CategorieService
from capitalcompass.services.ligne_budget_service import LigneBudgetService
from capitalcompass.templating import templates, url_avec_erreur

PALETTE = [
    "#059669", "#0ea5e9", "#6366f1", "#f59e0b", "#ec4899",
    "#14b8a6", "#8b5cf6", "#f97316", "#84cc16", "#64748b",
]

@dataclass
class Rubrique:

    cle: str  # sert à surligner l'onglet dans le menu
    url: str
    service: type[LigneBudgetService]
    titre: str
    sous_titre: str
    titre_liste: str
    titre_ajout: str
    titre_modification: str
    texte_vide: str
    confirmation_suppression: str
    exemple_designation: str
    seuil_annuel_eleve: float | None = None

def creer_routeur(rubrique: Rubrique) -> APIRouter:
    router = APIRouter(prefix=rubrique.url)
    classe_service = rubrique.service

    def contexte_commun(db: Session, erreur: str | None) -> dict:
        return {
            "rubrique": rubrique,
            "categories": CategorieService(db).lister(classe_service.type_categorie),
            "periodicites": PERIODICITES,
            "erreur": erreur,
        }

    @router.get("")
    def page_liste(
        request: Request, erreur: str | None = None, db: Session = Depends(get_db)
    ):
        service = classe_service(db)
        contexte = contexte_commun(db, erreur)
        contexte["lignes"] = service.lister_avec_parts()
        contexte["totaux"] = service.totaux()
        repartition = service.repartition_par_categorie()
        for rang, categorie in enumerate(repartition):
            categorie["couleur"] = PALETTE[rang % len(PALETTE)]
        contexte["repartition"] = repartition
        return templates.TemplateResponse(request, "ligne_budget.html", contexte)

    @router.post("")
    def creer(
        designation: str = Form(...),
        categorie_id: int = Form(...),
        montant: float = Form(...),
        periodicite: str = Form(...),
        db: Session = Depends(get_db),
    ):
        try:
            classe_service(db).ajouter(designation, categorie_id, montant, periodicite)
        except ValueError as erreur:
            return RedirectResponse(
                url_avec_erreur(rubrique.url, str(erreur)), status_code=303
            )
        return RedirectResponse(rubrique.url, status_code=303)

    @router.get("/{ligne_id}/modifier")
    def page_modifier(
        ligne_id: int,
        request: Request,
        erreur: str | None = None,
        db: Session = Depends(get_db),
    ):
        ligne = classe_service(db).obtenir(ligne_id)
        if ligne is None:
            raise HTTPException(status_code=404, detail="Élément introuvable")
        contexte = contexte_commun(db, erreur)
        contexte["ligne"] = ligne
        return templates.TemplateResponse(request, "ligne_budget_modifier.html", contexte)

    @router.post("/{ligne_id}/modifier")
    def modifier(
        ligne_id: int,
        designation: str = Form(...),
        categorie_id: int = Form(...),
        montant: float = Form(...),
        periodicite: str = Form(...),
        db: Session = Depends(get_db),
    ):
        try:
            ligne = classe_service(db).modifier(
                ligne_id, designation, categorie_id, montant, periodicite
            )
        except ValueError as erreur:
            return RedirectResponse(
                url_avec_erreur(f"{rubrique.url}/{ligne_id}/modifier", str(erreur)),
                status_code=303,
            )
        if ligne is None:
            raise HTTPException(status_code=404, detail="Élément introuvable")
        return RedirectResponse(rubrique.url, status_code=303)

    @router.post("/{ligne_id}/supprimer")
    def supprimer(ligne_id: int, db: Session = Depends(get_db)):
        classe_service(db).supprimer(ligne_id)
        return RedirectResponse(rubrique.url, status_code=303)

    return router