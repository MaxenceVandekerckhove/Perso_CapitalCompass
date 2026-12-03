from capitalcompass.routes.ligne_budget import Rubrique, creer_routeur
from capitalcompass.services.depense_service import DepenseService

RUBRIQUE = Rubrique(
    cle="depenses",
    url="/depenses",
    service=DepenseService,
    titre="Dépenses",
    sous_titre="Tes dépenses récurrentes et leur coût dans le temps.",
    titre_liste="Mes dépenses",
    titre_ajout="Ajouter une dépense",
    titre_modification="Modifier une dépense",
    texte_vide="Aucune dépense pour le moment. Ajoute la première ci-dessous.",
    confirmation_suppression="Supprimer cette dépense ?",
    exemple_designation="Loyer",
    seuil_annuel_eleve=1000,
)

router = creer_routeur(RUBRIQUE)