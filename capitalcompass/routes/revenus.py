from capitalcompass.routes.ligne_budget import Rubrique, creer_routeur
from capitalcompass.services.revenu_service import RevenuService

RUBRIQUE = Rubrique(
    cle="revenus",
    url="/revenus",
    service=RevenuService,
    titre="Revenus",
    sous_titre="Tes revenus et leur projection dans le temps.",
    titre_liste="Mes revenus",
    titre_ajout="Ajouter un revenu",
    titre_modification="Modifier un revenu",
    texte_vide="Aucun revenu pour le moment. Ajoute le premier ci-dessous.",
    confirmation_suppression="Supprimer ce revenu ?",
    exemple_designation="Salaire",
)

router = creer_routeur(RUBRIQUE)