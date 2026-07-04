"""
Classe Equipe.
- Agrège des Joueur (relation d'agrégation) :
  un joueur peut exister sans équipe (agent libre, transfert).
- Associée à Entraineur : une équipe est dirigée par un entraîneur,
  mais l'entraîneur existe indépendamment de l'équipe.
- Associée à Match (via la Ligue).
"""

from joueur import Joueur
from entraineur import Entraineur


class Equipe:
    """Représente une franchise NBA (nom, ville, effectif, entraîneur, résultats)."""

    def __init__(self, nom: str, ville: str, entraineur: Entraineur = None):
        self._nom = nom
        self._ville = ville
        # Agrégation : liste de joueurs (les joueurs existent indépendamment)
        self._joueurs: list[Joueur] = []
        # Association : l'entraîneur est référencé, pas créé ici
        self._entraineur: Entraineur = entraineur
        self._victoires = 0
        self._defaites = 0

    # ── Getters ──────────────────────────────────────────────────────────────

    @property
    def nom(self) -> str:
        return self._nom

    @property
    def ville(self) -> str:
        return self._ville

    @property
    def entraineur(self) -> Entraineur:
        return self._entraineur

    @property
    def victoires(self) -> int:
        return self._victoires

    @property
    def defaites(self) -> int:
        return self._defaites

    # ── Setters ──────────────────────────────────────────────────────────────

    @entraineur.setter
    def entraineur(self, e: Entraineur) -> None:
        self._entraineur = e

    # ── Gestion de l'effectif ────────────────────────────────────────────────

    def ajouter_joueur(self, joueur: Joueur) -> None:
        """Ajoute un joueur à l'effectif (agrégation)."""
        if joueur not in self._joueurs:
            self._joueurs.append(joueur)

    def retirer_joueur(self, joueur: Joueur) -> bool:
        """Retire un joueur de l'effectif. Retourne True si trouvé."""
        if joueur in self._joueurs:
            self._joueurs.remove(joueur)
            return True
        return False

    def effectif(self) -> list[Joueur]:
        """Retourne la liste des joueurs actuels."""
        return list(self._joueurs)

    def chercher_joueur(self, nom: str) -> Joueur | None:
        """Recherche un joueur par son nom de famille."""
        for j in self._joueurs:
            if j.nom.lower() == nom.lower():
                return j
        return None

    # ── Résultats ────────────────────────────────────────────────────────────

    def enregistrer_victoire(self) -> None:
        self._victoires += 1

    def enregistrer_defaite(self) -> None:
        self._defaites += 1

    def bilan(self) -> str:
        total = self._victoires + self._defaites
        pct = round(self._victoires / total * 100, 1) if total > 0 else 0.0
        return f"{self._victoires}V - {self._defaites}D ({pct}%)"

    # ── Analyse ──────────────────────────────────────────────────────────────

    def meilleur_marqueur(self) -> Joueur | None:
        """Retourne le joueur avec la meilleure moyenne de points."""
        if not self._joueurs:
            return None
        return max(self._joueurs, key=lambda j: j.moyenne_points())

    # ── Affichage ────────────────────────────────────────────────────────────

    def __str__(self) -> str:
        coach = str(self._entraineur) if self._entraineur else "Aucun entraîneur"
        return (
            f"{'='*50}\n"
            f"  {self._nom} ({self._ville})\n"
            f"  Bilan : {self.bilan()}\n"
            f"  {coach}\n"
            f"  Effectif ({len(self._joueurs)} joueurs) :\n"
            + "\n".join(f"    • {j}" for j in self._joueurs)
            + f"\n{'='*50}"
        )
