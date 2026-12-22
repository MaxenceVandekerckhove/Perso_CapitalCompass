from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from capitalcompass.database import Base, SessionLocal, engine
import capitalcompass.models  # noqa: F401
from capitalcompass.routes import assurance_vie, categories, depenses, epargne, livrets, pea, revenus
from capitalcompass.services.categorie_service import CategorieService

DOSSIER_STATIC = Path(__file__).resolve().parent / "capitalcompass" / "static"

Base.metadata.create_all(bind=engine)

with SessionLocal() as session:
    CategorieService(session).initialiser_par_defaut()

app = FastAPI()
app.mount("/static", StaticFiles(directory=DOSSIER_STATIC), name="static")
app.include_router(revenus.router)
app.include_router(depenses.router)
app.include_router(epargne.router)
app.include_router(livrets.router)
app.include_router(assurance_vie.router)
app.include_router(pea.router)
app.include_router(categories.router)


@app.get("/")
def accueil():
    # En attendant le Dashboard, on envoie sur la page des revenus
    return RedirectResponse("/revenus")