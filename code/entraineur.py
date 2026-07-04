"""
Classe Entraineur.
- Hérite de Personne (relation d'héritage).
- Associée à Equipe (une équipe est dirigée par un entraîneur).
"""

from datetime import date
from personne import Personne


class Entraineur(Personne):
    """Représente l'entraîneur principal d'une équipe NBA."""

    def __init__(
        self,
        nom: str,
        prenom: str,
        date_naissance: date,
        nationalite: str,
        annees_experience: int,
    ):
        super().__init__(nom, prenom, date_naissance, nationalite)
        self._annees_experience = annees_experience

    # ── Getters ──────────────────────────────────────────────────────────────

    @property
    def annees_experience(self) -> int:
        return self._annees_experience

    # ── Méthodes ─────────────────────────────────────────────────────────────

    def __str__(self) -> str:
        return (
            f"Coach {self._prenom} {self._nom} | "
            f"{self._nationalite} | "
            f"{self._annees_experience} ans d'expérience"
        )
