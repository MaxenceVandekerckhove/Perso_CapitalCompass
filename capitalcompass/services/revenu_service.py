from capitalcompass.models import Revenu
from capitalcompass.models.categorie import TYPE_REVENU
from capitalcompass.services.ligne_budget_service import LigneBudgetService


class RevenuService(LigneBudgetService):
    modele = Revenu
    type_categorie = TYPE_REVENU