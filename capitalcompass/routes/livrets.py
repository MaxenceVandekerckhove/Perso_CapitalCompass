from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from capitalcompass.couleurs import PALETTE
from capitalcompass.database import get_db
from capitalcompass.services.livret_service import LivretService
from capitalcompass.templating import templates, url_avec_erreur

router = APIRouter(prefix="/livrets")


def donnees_graphiques(livrets) -> list[dict]:
    return [
        {
            "nom": livret.designation,
            "benefices": livret.benefices,
            "taux_completion": livret.taux_completion,
            "montant_actuel": livret.montant_actuel,
            "montant_maximum": livret.montant_maximum,
            "couleur": PALETTE[rang % len(PALETTE)],
        }
        for rang, livret in enumerate(livrets)
    ]


@router.get("")
def page_livrets(
    request: Request, erreur: str | None = None, db: Session = Depends(get_db)
):
    service = LivretService(db)
    livrets = service.lister()
    return templates.TemplateResponse(
        request,
        "livrets.html",
        {
            "livrets": livrets,
            "totaux": service.totaux(),
            "graphiques": donnees_graphiques(livrets),
            "erreur": erreur,
        },
    )


@router.post("")
def creer_livret(
    designation: str = Form(...),
    montant_investi: float = Form(...),
    montant_actuel: float = Form(...),
    montant_maximum: float = Form(...),
    taux: float = Form(...),
    db: Session = Depends(get_db),
):
    try:
        LivretService(db).ajouter(
            designation=designation,
            montant_investi=montant_investi,
            montant_actuel=montant_actuel,
            montant_maximum=montant_maximum,
            taux=taux,
        )
    except ValueError as erreur:
        return RedirectResponse(url_avec_erreur("/livrets", str(erreur)), status_code=303)
    return RedirectResponse("/livrets", status_code=303)


@router.get("/{livret_id}/modifier")
def page_modifier(
    livret_id: int,
    request: Request,
    erreur: str | None = None,
    db: Session = Depends(get_db),
):
    livret = LivretService(db).obtenir(livret_id)
    if livret is None:
        raise HTTPException(status_code=404, detail="Livret introuvable")
    return templates.TemplateResponse(
        request, "livret_modifier.html", {"livret": livret, "erreur": erreur}
    )


@router.post("/{livret_id}/modifier")
def modifier_livret(
    livret_id: int,
    designation: str = Form(...),
    montant_investi: float = Form(...),
    montant_actuel: float = Form(...),
    montant_maximum: float = Form(...),
    taux: float = Form(...),
    db: Session = Depends(get_db),
):
    try:
        livret = LivretService(db).modifier(
            livret_id,
            designation=designation,
            montant_investi=montant_investi,
            montant_actuel=montant_actuel,
            montant_maximum=montant_maximum,
            taux=taux,
        )
    except ValueError as erreur:
        return RedirectResponse(
            url_avec_erreur(f"/livrets/{livret_id}/modifier", str(erreur)), status_code=303
        )
    if livret is None:
        raise HTTPException(status_code=404, detail="Livret introuvable")
    return RedirectResponse("/livrets", status_code=303)


@router.post("/{livret_id}/supprimer")
def supprimer_livret(livret_id: int, db: Session = Depends(get_db)):
    LivretService(db).supprimer(livret_id)
    return RedirectResponse("/livrets", status_code=303)