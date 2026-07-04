"""
Classe Joueur.
- Hérite de Personne (relation d'héritage).
- Compose des StatistiqueJoueur (relation de composition) :
  les statistiques sont créées et détruites avec le joueur.
"""

from datetime import date
from personne import Personne
from statistique_joueur import StatistiqueJoueur


class Joueur(Personne):
    """Représente un joueur NBA avec ses informations et statistiques par match."""

    def __init__(
        self,
        nom: str,
        prenom: str,
        date_naissance: date,
        nationalite: str,
        poste: str,
        taille: float,
        numero: str,
        debut_nba: date,
    ):
        super().__init__(nom, prenom, date_naissance, nationalite)
        self._poste = poste          # ex. "G", "F", "C"
        self._taille = taille        # en mètres
        self._numero = numero        # numéro de maillot
        self._debut_nba = debut_nba
        # Composition : les statistiques appartiennent entièrement au joueur
        self._statistiques: list[StatistiqueJoueur] = []

    # ── Getters ──────────────────────────────────────────────────────────────

    @property
    def poste(self) -> str:
        return self._poste

    @property
    def taille(self) -> float:
        return self._taille

    @property
    def numero(self) -> str:
        return self._numero

    @property
    def debut_nba(self) -> date:
        return self._debut_nba

    @property
    def statistiques(self) -> list:
        return list(self._statistiques)

    # ── Méthodes ─────────────────────────────────────────────────────────────

    def ajouter_statistique(self, stat: StatistiqueJoueur) -> None:
        """Ajoute une ligne de statistiques pour un match donné."""
        self._statistiques.append(stat)

    def _moyenne(self, attribut: str) -> float:
        if not self._statistiques:
            return 0.0
        valeurs = [getattr(s, attribut) for s in self._statistiques]
        return round(sum(valeurs) / len(valeurs), 2)

    def moyenne_points(self) -> float:
        return self._moyenne("points")

    def moyenne_passes(self) -> float:
        return self._moyenne("passes")

    def moyenne_rebonds(self) -> float:
        return self._moyenne("rebonds")

    def moyenne_minutes(self) -> float:
        return self._moyenne("minutes_jouees")

    def nombre_matchs(self) -> int:
        return len(self._statistiques)

    def __str__(self) -> str:
        return (
            f"{self._prenom} {self._nom} | #{self._numero} | {self._poste} | "
            f"{self._taille}m | {self._nationalite} | "
            f"NBA depuis {self._debut_nba.year} | "
            f"{self.nombre_matchs()} matchs | "
            f"Moy: {self.moyenne_points()} pts / "
            f"{self.moyenne_passes()} ast / "
            f"{self.moyenne_rebonds()} reb"
        )
