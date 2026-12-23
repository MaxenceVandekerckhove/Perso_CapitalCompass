import requests

URL_PRIX = "https://api.coingecko.com/api/v3/simple/price"


class CoursCryptoService:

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
            reponse.raise_for_status()
            donnees = reponse.json()
        except Exception:
            return {identifiant: None for identifiant in uniques}

        cours = {}
        for identifiant in uniques:
            valeur = donnees.get(identifiant, {}).get("eur")
            ok = isinstance(valeur, (int, float)) and valeur > 0
            cours[identifiant] = float(valeur) if ok else None
        return cours