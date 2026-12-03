from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from capitalcompass.database import get_db
from capitalcompass.services.epargne_service import EpargneService
from capitalcompass.templating import templates, url_avec_erreur

router = APIRouter(prefix="/epargne")


@router.get("")
def page_epargne(
    request: Request, erreur: str | None = None, db: Session = Depends(get_db)
):
    synthese = EpargneService(db).synthese()
    return templates.TemplateResponse(
        request, "epargne.html", {"synthese": synthese, "erreur": erreur}
    )


@router.post("/marge")
def definir_marge(marge_mensuelle: float = Form(...), db: Session = Depends(get_db)):
    try:
        EpargneService(db).definir_marge_mensuelle(marge_mensuelle)
    except ValueError as erreur:
        return RedirectResponse(url_avec_erreur("/epargne", str(erreur)), status_code=303)
    return RedirectResponse("/epargne", status_code=303)