"""
Classe Ligue.
- Agrège des Equipe (relation d'agrégation).
- Agrège des Match (relation d'agrégation).
Point d'entrée principal des analyses globales.
"""

from equipe import Equipe
from match import Match
from joueur import Joueur


class Ligue:
    """Représente la ligue NBA : gère équipes, matchs et analyses globales."""

    def __init__(self, nom: str = "NBA"):
        self._nom = nom
        # Agrégation : équipes et matchs existent indépendamment de la ligue
        self._equipes: list[Equipe] = []
        self._matchs: list[Match] = []

    # ── Getters ──────────────────────────────────────────────────────────────

    @property
    def nom(self) -> str:
        return self._nom

    @property
    def equipes(self) -> list[Equipe]:
        return list(self._equipes)

    @property
    def matchs(self) -> list[Match]:
        return list(self._matchs)

    # ── Gestion des équipes ──────────────────────────────────────────────────

    def ajouter_equipe(self, equipe: Equipe) -> None:
        if equipe not in self._equipes:
            self._equipes.append(equipe)

    def chercher_equipe(self, nom: str) -> Equipe | None:
        for e in self._equipes:
            if e.nom.lower() == nom.lower():
                return e
        return None

    # ── Gestion des matchs ───────────────────────────────────────────────────

    def ajouter_match(self, match: Match) -> None:
        if match not in self._matchs:
            self._matchs.append(match)

    # ── Analyses ─────────────────────────────────────────────────────────────

    def classement(self) -> list[Equipe]:
        """
        Retourne les équipes triées par victoires décroissantes.
        En cas d'égalité, le pourcentage de victoires départage.
        """
        return sorted(
            self._equipes,
            key=lambda e: (e.victoires, -e.defaites),
            reverse=True,
        )

    def afficher_classement(self) -> None:
        """Affiche le classement formaté dans la console."""
        print(f"\n{'='*55}")
        print(f"  Classement {self._nom}")
        print(f"{'='*55}")
        print(f"  {'#':<4}{'Equipe':<25}{'V':<6}{'D':<6}{'Bilan'}")
        print(f"  {'-'*50}")
        for rang, equipe in enumerate(self.classement(), start=1):
            print(
                f"  {rang:<4}{equipe.nom:<25}"
                f"{equipe.victoires:<6}{equipe.defaites:<6}{equipe.bilan()}"
            )
        print(f"{'='*55}\n")

    def meilleur_marqueur(self) -> Joueur | None:
        """Retourne le joueur avec la meilleure moyenne de points toutes équipes."""
        tous = [j for e in self._equipes for j in e.effectif()]
        if not tous:
            return None
        return max(tous, key=lambda j: j.moyenne_points())

    def top_marqueurs(self, n: int = 10) -> list[Joueur]:
        """Retourne les n meilleurs marqueurs de la ligue."""
        tous = [j for e in self._equipes for j in e.effectif()]
        return sorted(tous, key=lambda j: j.moyenne_points(), reverse=True)[:n]

    def comparer_joueurs(self, joueur1: Joueur, joueur2: Joueur) -> None:
        """Affiche une comparaison côte à côte de deux joueurs."""
        print(f"\n{'='*60}")
        print(f"  Comparaison : {joueur1.prenom} {joueur1.nom}"
              f" vs {joueur2.prenom} {joueur2.nom}")
        print(f"{'='*60}")
        stats = [
            ("Matchs joués",  joueur1.nombre_matchs(),   joueur2.nombre_matchs()),
            ("Moy. points",   joueur1.moyenne_points(),  joueur2.moyenne_points()),
            ("Moy. passes",   joueur1.moyenne_passes(),  joueur2.moyenne_passes()),
            ("Moy. rebonds",  joueur1.moyenne_rebonds(), joueur2.moyenne_rebonds()),
            ("Moy. minutes",  joueur1.moyenne_minutes(), joueur2.moyenne_minutes()),
        ]
        for libelle, v1, v2 in stats:
            gagnant = (
                " ◀" if v1 > v2 else
                "▶ " if v2 > v1 else "  ="
            )
            print(f"  {libelle:<18} {str(v1):<12} {str(v2):<12} {gagnant}")
        print(f"{'='*60}\n")

    def resultats_equipe(self, equipe: Equipe) -> list[Match]:
        """Retourne tous les matchs joués par une équipe donnée."""
        return [
            m for m in self._matchs
            if equipe in (m.equipe_domicile, m.equipe_exterieur)
        ]

    def __str__(self) -> str:
        return (
            f"Ligue : {self._nom} | "
            f"{len(self._equipes)} équipes | "
            f"{len(self._matchs)} matchs enregistrés"
        )
