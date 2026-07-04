"""
Source de données NBA pour le projet d'analyse.

Utilise l'API BALLDONTLIE (successeur de l'ancienne API "free-nba" de
RapidAPI référencée dans le sujet) pour récupérer équipes, joueurs et matchs
réels : https://www.balldontlie.io

Limite connue du niveau gratuit : l'endpoint /stats (statistiques par match)
n'est PAS accessible sans abonnement payant. Ce module fournit donc aussi un
générateur de statistiques synthétiques mais plausibles, pour pouvoir
développer et démontrer la classe StatistiqueJoueur sans dépendre d'un
abonnement payant.
"""

import os
import random

import requests

BASE_URL = "https://api.balldontlie.io/v1"


class NBADataSource:
    """Point d'accès unique aux données NBA (réelles + synthétiques)."""

    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("BALLDONTLIE_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Cle API manquante. Definissez BALLDONTLIE_API_KEY dans "
                "votre fichier .env, ou passez-la explicitement : "
                "NBADataSource(api_key='...')."
            )
        self._headers = {"Authorization": self.api_key}

    def _get(self, endpoint, params=None):
        response = requests.get(
            f"{BASE_URL}/{endpoint}",
            headers=self._headers,
            params=params,
            timeout=10,
        )
        response.raise_for_status()
        return response.json()

    def get_teams(self):
        """Retourne la liste des 30 équipes NBA."""
        return self._get("teams")["data"]

    def get_players(self, team_ids=None, search=None, per_page=25):
        """Retourne une liste de joueurs, filtrable par équipe ou par nom."""
        params = {"per_page": per_page}
        if team_ids:
            params["team_ids[]"] = team_ids
        if search:
            params["search"] = search
        return self._get("players", params=params)["data"]

    def get_games(self, team_ids=None, seasons=None, per_page=25):
        """Retourne une liste de matchs, filtrable par équipe ou saison."""
        params = {"per_page": per_page}
        if team_ids:
            params["team_ids[]"] = team_ids
        if seasons:
            params["seasons[]"] = seasons
        return self._get("games", params=params)["data"]

    @staticmethod
    def generate_synthetic_stats(player_id, game_id, poste="G"):
        """
        Génère une ligne de statistiques plausible pour un joueur sur un
        match donné (points, passes, rebonds, minutes jouées).

        Seed déterministe basé sur (player_id, game_id) : le même joueur sur
        le même match donnera toujours les mêmes statistiques, ce qui rend
        les résultats reproductibles d'une exécution à l'autre.
        """
        rng = random.Random(player_id * 1_000_003 + game_id)
        profils = {
            "G": {"points": (8, 28), "passes": (3, 10), "rebonds": (1, 5)},
            "F": {"points": (10, 26), "passes": (1, 6), "rebonds": (3, 10)},
            "C": {"points": (6, 22), "passes": (0, 4), "rebonds": (5, 14)},
        }
        profil = profils.get(poste, profils["G"])
        return {
            "player_id": player_id,
            "game_id": game_id,
            "minutes_jouees": rng.randint(12, 38),
            "points": rng.randint(*profil["points"]),
            "passes": rng.randint(*profil["passes"]),
            "rebonds": rng.randint(*profil["rebonds"]),
        }
