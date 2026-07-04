"""
Classe Match.
- Associée à deux Equipe (relation d'association) :
  un match implique deux équipes sans les posséder.
"""

from datetime import date


class Match:
    """Représente un match NBA entre deux équipes."""

    def __init__(
        self,
        game_id: int,
        date_match: date,
        equipe_domicile,   # Equipe — import différé pour éviter la circularité
        equipe_exterieur,  # Equipe
        score_domicile: int = 0,
        score_exterieur: int = 0,
    ):
        self._game_id = game_id
        self._date = date_match
        # Association : les équipes sont référencées, pas créées ici
        self._equipe_domicile = equipe_domicile
        self._equipe_exterieur = equipe_exterieur
        self._score_domicile = score_domicile
        self._score_exterieur = score_exterieur
        self._joue = score_domicile > 0 or score_exterieur > 0

    # ── Getters ──────────────────────────────────────────────────────────────

    @property
    def game_id(self) -> int:
        return self._game_id

    @property
    def date(self) -> date:
        return self._date

    @property
    def equipe_domicile(self):
        return self._equipe_domicile

    @property
    def equipe_exterieur(self):
        return self._equipe_exterieur

    @property
    def score_domicile(self) -> int:
        return self._score_domicile

    @property
    def score_exterieur(self) -> int:
        return self._score_exterieur

    # ── Méthodes ─────────────────────────────────────────────────────────────

    def vainqueur(self):
        """Retourne l'équipe vainqueur, ou None si match nul / non joué."""
        if not self._joue:
            return None
        if self._score_domicile > self._score_exterieur:
            return self._equipe_domicile
        if self._score_exterieur > self._score_domicile:
            return self._equipe_exterieur
        return None  # match nul (rare en NBA)

    def perdant(self):
        """Retourne l'équipe perdante."""
        v = self.vainqueur()
        if v is None:
            return None
        return (
            self._equipe_exterieur
            if v == self._equipe_domicile
            else self._equipe_domicile
        )

    def enregistrer_score(self, score_dom: int, score_ext: int) -> None:
        """Enregistre le score final et met à jour les bilans des équipes."""
        self._score_domicile = score_dom
        self._score_exterieur = score_ext
        self._joue = True
        v = self.vainqueur()
        p = self.perdant()
        if v:
            v.enregistrer_victoire()
        if p:
            p.enregistrer_defaite()

    def resume(self) -> str:
        """Retourne un résumé textuel du match."""
        statut = (
            f"{self._score_domicile} - {self._score_exterieur}"
            if self._joue
            else "À venir"
        )
        vainqueur = self.vainqueur()
        vainqueur_txt = f" | Vainqueur : {vainqueur.nom}" if vainqueur else ""
        return (
            f"[{self._date}] "
            f"{self._equipe_domicile.nom} vs {self._equipe_exterieur.nom} "
            f"| {statut}{vainqueur_txt}"
        )

    def __str__(self) -> str:
        return self.resume()
