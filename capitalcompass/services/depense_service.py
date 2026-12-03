from capitalcompass.models import Depense
from capitalcompass.models.categorie import TYPE_DEPENSE
from capitalcompass.services.ligne_budget_service import LigneBudgetService


class DepenseService(LigneBudgetService):
    modele = Depense
    type_categorie = TYPE_DEPENSE