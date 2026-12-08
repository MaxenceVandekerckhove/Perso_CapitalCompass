from datetime import date

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from capitalcompass.couleurs import PALETTE
from capitalcompass.database import get_db
from capitalcompass.models.ligne_assurance_vie import TYPES_SUPPORT
from capitalcompass.services.contrat_assurance_vie_service import ContratAssuranceVieService
from capitalcompass.services.ligne_assurance_vie_service import LigneAssuranceVieService
from capitalcompass.templating import templates, url_avec_erreur

URL = "/assurance-vie"
router = APIRouter(prefix=URL)


def lire_date(valeur: str) -> date | None:
    valeur = valeur.strip()
    return date.fromisoformat(valeur) if valeur else None


def lire_taux(valeur: str) -> float | None:
    valeur = valeur.strip().replace(",", ".")
    return float(valeur) if valeur else None


def donnees_graphiques(service: LigneAssuranceVieService) -> dict:
    types = service.repartition_par_type()
    for rang, element in enumerate(types):
        element["couleur"] = PALETTE[rang % len(PALETTE)]
    lignes = [
        {
            "nom": ligne.designation,
            "contrat": ligne.contrat.designation,
            "benefices": ligne.benefices,
            "couleur": PALETTE[rang % len(PALETTE)],
        }
        for rang, ligne in enumerate(service.lister())
    ]
    return {"types": types, "lignes": lignes}


@router.get("")
def page_assurance_vie(
    request: Request, erreur: str | None = None, db: Session = Depends(get_db)
):
    lignes_service = LigneAssuranceVieService(db)
    return templates.TemplateResponse(
        request,
        "assurance_vie.html",
        {
            "contrats": ContratAssuranceVieService(db).lister(),
            "totaux": lignes_service.totaux(),
            "types_support": TYPES_SUPPORT,
            "graphiques": donnees_graphiques(lignes_service),
            "erreur": erreur,
        },
    )


# ---------- Contrats ----------

@router.post("/contrats")
def creer_contrat(
    designation: str = Form(...),
    date_ouverture: str = Form(""),
    db: Session = Depends(get_db),
):
    try:
        ContratAssuranceVieService(db).ajouter(
            designation=designation, date_ouverture=lire_date(date_ouverture)
        )
    except ValueError as erreur:
        return RedirectResponse(url_avec_erreur(URL, str(erreur)), status_code=303)
    return RedirectResponse(URL, status_code=303)


@router.get("/contrats/{contrat_id}/modifier")
def page_modifier_contrat(
    contrat_id: int,
    request: Request,
    erreur: str | None = None,
    db: Session = Depends(get_db),
):
    contrat = ContratAssuranceVieService(db).obtenir(contrat_id)
    if contrat is None:
        raise HTTPException(status_code=404, detail="Contrat introuvable")
    return templates.TemplateResponse(
        request, "contrat_assurance_vie_modifier.html", {"contrat": contrat, "erreur": erreur}
    )


@router.post("/contrats/{contrat_id}/modifier")
def modifier_contrat(
    contrat_id: int,
    designation: str = Form(...),
    date_ouverture: str = Form(""),
    db: Session = Depends(get_db),
):
    try:
        contrat = ContratAssuranceVieService(db).modifier(
            contrat_id, designation=designation, date_ouverture=lire_date(date_ouverture)
        )
    except ValueError as erreur:
        return RedirectResponse(
            url_avec_erreur(f"{URL}/contrats/{contrat_id}/modifier", str(erreur)),
            status_code=303,
        )
    if contrat is None:
        raise HTTPException(status_code=404, detail="Contrat introuvable")
    return RedirectResponse(URL, status_code=303)


@router.post("/contrats/{contrat_id}/supprimer")
def supprimer_contrat(contrat_id: int, db: Session = Depends(get_db)):
    try:
        ContratAssuranceVieService(db).supprimer(contrat_id)
    except ValueError as erreur:
        return RedirectResponse(url_avec_erreur(URL, str(erreur)), status_code=303)
    return RedirectResponse(URL, status_code=303)


# ---------- Lignes ----------

@router.post("/lignes")
def creer_ligne(
    contrat_id: int = Form(...),
    designation: str = Form(...),
    type_support: str = Form(...),
    montant_investi: float = Form(...),
    montant_actuel: float = Form(...),
    taux: str = Form(""),
    db: Session = Depends(get_db),
):
    try:
        LigneAssuranceVieService(db).ajouter(
            designation=designation,
            contrat_id=contrat_id,
            type_support=type_support,
            montant_investi=montant_investi,
            montant_actuel=montant_actuel,
            taux=lire_taux(taux),
        )
    except ValueError as erreur:
        return RedirectResponse(url_avec_erreur(URL, str(erreur)), status_code=303)
    return RedirectResponse(URL, status_code=303)


@router.get("/lignes/{ligne_id}/modifier")
def page_modifier_ligne(
    ligne_id: int,
    request: Request,
    erreur: str | None = None,
    db: Session = Depends(get_db),
):
    ligne = LigneAssuranceVieService(db).obtenir(ligne_id)
    if ligne is None:
        raise HTTPException(status_code=404, detail="Ligne introuvable")
    return templates.TemplateResponse(
        request,
        "ligne_assurance_vie_modifier.html",
        {
            "ligne": ligne,
            "contrats": ContratAssuranceVieService(db).lister(),
            "types_support": TYPES_SUPPORT,
            "erreur": erreur,
        },
    )


@router.post("/lignes/{ligne_id}/modifier")
def modifier_ligne(
    ligne_id: int,
    contrat_id: int = Form(...),
    designation: str = Form(...),
    type_support: str = Form(...),
    montant_investi: float = Form(...),
    montant_actuel: float = Form(...),
    taux: str = Form(""),
    db: Session = Depends(get_db),
):
    try:
        ligne = LigneAssuranceVieService(db).modifier(
            ligne_id,
            designation=designation,
            contrat_id=contrat_id,
            type_support=type_support,
            montant_investi=montant_investi,
            montant_actuel=montant_actuel,
            taux=lire_taux(taux),
        )
    except ValueError as erreur:
        return RedirectResponse(
            url_avec_erreur(f"{URL}/lignes/{ligne_id}/modifier", str(erreur)), status_code=303
        )
    if ligne is None:
        raise HTTPException(status_code=404, detail="Ligne introuvable")
    return RedirectResponse(URL, status_code=303)


@router.post("/lignes/{ligne_id}/supprimer")
def supprimer_ligne(ligne_id: int, db: Session = Depends(get_db)):
    LigneAssuranceVieService(db).supprimer(ligne_id)
    return RedirectResponse(URL, status_code=303)