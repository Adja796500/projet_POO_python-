"""
Classe StatistiqueJoueur.
- En relation de composition avec Joueur :
  une statistique n'existe pas indépendamment du joueur à qui elle appartient.
"""


class StatistiqueJoueur:
    """Statistiques d'un joueur pour un match donné."""

    def __init__(
        self,
        game_id: int,
        points: int,
        passes: int,
        rebonds: int,
        minutes_jouees: float,
    ):
        self._game_id = game_id
        self._points = points
        self._passes = passes
        self._rebonds = rebonds
        self._minutes_jouees = minutes_jouees

    # ── Getters ──────────────────────────────────────────────────────────────

    @property
    def game_id(self) -> int:
        return self._game_id

    @property
    def points(self) -> int:
        return self._points

    @property
    def passes(self) -> int:
        return self._passes

    @property
    def rebonds(self) -> int:
        return self._rebonds

    @property
    def minutes_jouees(self) -> float:
        return self._minutes_jouees

    # ── Méthodes ─────────────────────────────────────────────────────────────

    def __str__(self) -> str:
        return (
            f"Match {self._game_id} | "
            f"{self._points} pts | {self._passes} ast | "
            f"{self._rebonds} reb | {self._minutes_jouees} min"
        )
