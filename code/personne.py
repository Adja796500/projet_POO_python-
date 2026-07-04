"""
Classe abstraite Personne.
Classe mère de Joueur et Entraineur (relation d'héritage).
"""

from abc import ABC, abstractmethod
from datetime import date


class Personne(ABC):
    """Représente une personne (abstraite) : base commune à Joueur et Entraineur."""

    def __init__(self, nom: str, prenom: str, date_naissance: date, nationalite: str):
        self._nom = nom
        self._prenom = prenom
        self._date_naissance = date_naissance
        self._nationalite = nationalite

    # ── Getters ──────────────────────────────────────────────────────────────

    @property
    def nom(self) -> str:
        return self._nom

    @property
    def prenom(self) -> str:
        return self._prenom

    @property
    def date_naissance(self) -> date:
        return self._date_naissance

    @property
    def nationalite(self) -> str:
        return self._nationalite

    # ── Méthodes ─────────────────────────────────────────────────────────────

    def age(self) -> int:
        """Retourne l'âge en années révolues."""
        aujourd_hui = date.today()
        return (
            aujourd_hui.year - self._date_naissance.year
            - (
                (aujourd_hui.month, aujourd_hui.day)
                < (self._date_naissance.month, self._date_naissance.day)
            )
        )

    @abstractmethod
    def __str__(self) -> str:
        pass
