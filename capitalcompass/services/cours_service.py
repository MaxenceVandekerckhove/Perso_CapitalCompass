import math

import yfinance as yf


class CoursService:

    def dernier_cours(self, ticker: str) -> float | None:
        action = yf.Ticker(ticker)
        for lecture in (self._dernier_prix, self._derniere_cloture):
            try:
                cours = lecture(action)
            except Exception:
                continue
            if cours is not None and not math.isnan(cours) and cours > 0:
                return float(cours)
        return None

    def cours_par_ticker(self, tickers: list[str]) -> dict[str, float | None]:
        return {ticker: self.dernier_cours(ticker) for ticker in set(tickers)}

    @staticmethod
    def _dernier_prix(action) -> float | None:
        return action.fast_info["last_price"]

    @staticmethod
    def _derniere_cloture(action) -> float | None:
        clotures = action.history(period="5d")["Close"].dropna()
        return None if clotures.empty else float(clotures.iloc[-1])