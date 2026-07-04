"""
Script de test de connexion à l'API BALLDONTLIE (NBA).

Usage :
    1. Créez un compte gratuit sur https://app.balldontlie.io
    2. Copiez votre clé API dans un fichier .env (voir .env.example)
    3. Exécutez : python code/test_api.py

Ce script vérifie que les endpoints accessibles sur l'offre gratuite
répondent correctement, et confirme que l'endpoint /stats (statistiques par
match) est bien bloqué sans abonnement payant — c'est un comportement
attendu, pas une erreur de configuration.
"""

import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get("BALLDONTLIE_API_KEY")
BASE_URL = "https://api.balldontlie.io/v1"


def test_endpoint(name, path, params=None, expect_blocked=False):
    headers = {"Authorization": API_KEY} if API_KEY else {}
    try:
        r = requests.get(
            f"{BASE_URL}/{path}", headers=headers, params=params, timeout=10
        )
    except requests.RequestException as e:
        print(f"[ERREUR RESEAU] {name} : {e}")
        return False

    if expect_blocked:
        if r.status_code == 401:
            print(f"[OK - confirme] {name} : bloque sur l'offre gratuite (401), comme attendu.")
            return True
        print(f"[INATTENDU] {name} : code {r.status_code} (attendu : 401 sur l'offre gratuite)")
        return False

    if r.status_code == 200:
        n = len(r.json().get("data", []))
        print(f"[OK] {name} : {n} resultat(s) recu(s).")
        return True

    print(f"[ECHEC] {name} : code {r.status_code} - {r.text[:200]}")
    return False


def main():
    if not API_KEY:
        print("BALLDONTLIE_API_KEY n'est pas definie.")
        print("Creez un fichier .env a partir de .env.example puis relancez.")
        sys.exit(1)

    print("Test de connexion a l'API BALLDONTLIE...\n")
    ok_teams = test_endpoint("Equipes (/teams)", "teams")
    ok_players = test_endpoint("Joueurs (/players)", "players", {"per_page": 5})
    ok_games = test_endpoint("Matchs (/games)", "games", {"per_page": 5, "seasons[]": 2024})
    test_endpoint("Stats par match (/stats)", "stats", {"per_page": 1}, expect_blocked=True)

    print("\nResume :")
    print(f"  Equipes : {'disponible' if ok_teams else 'INDISPONIBLE'}")
    print(f"  Joueurs : {'disponible' if ok_players else 'INDISPONIBLE'}")
    print(f"  Matchs  : {'disponible' if ok_games else 'INDISPONIBLE'}")
    print("  Stats par match : non disponible sur l'offre gratuite -> utiliser")
    print("                    NBADataSource.generate_synthetic_stats()")


if __name__ == "__main__":
    main()
