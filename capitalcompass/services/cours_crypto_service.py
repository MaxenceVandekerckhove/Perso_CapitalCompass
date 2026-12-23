import requests

URL_PRIX = "https://api.coingecko.com/api/v3/simple/price"


class CoursCryptoService:
    """Récupère les cours en euros via CoinGecko. Aucune erreur n'est levée : None = cours indisponible."""

    def cours_par_identifiant(self, identifiants: list[str]) -> dict[str, float | None]:
        uniques = sorted(set(identifiants))
        if not uniques:
            return {}
        try:
            reponse = requests.get(
                URL_PRIX,
                params={"ids": ",".join(uniques), "vs_currencies": "eur"},
                timeout=10,
            )
            reponse.raise_for_status()  # 429 = limite d'appels atteinte
            donnees = reponse.json()
        except Exception:  # réseau coupé, limite atteinte, réponse inattendue...
            return {identifiant: None for identifiant in uniques}

        cours = {}
        for identifiant in uniques:
            valeur = donnees.get(identifiant, {}).get("eur")
            ok = isinstance(valeur, (int, float)) and valeur > 0
            cours[identifiant] = float(valeur) if ok else None
        return cours