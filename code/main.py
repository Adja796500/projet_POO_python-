"""
Point d'entrée de l'application NBA
"""
import os
import sys
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Vérifier la clé API
if not os.environ.get("BALLDONTLIE_API_KEY"):
    print("ERREUR: BALLDONTLIE_API_KEY non définie dans .env")
    sys.exit(1)

# Lancer l'interface graphique
try:
    from app_nba import main
    main()
except ImportError as e:
    print("Erreur d'importation:", e)
    print("Assurez-vous que customtkinter est installé: pip install customtkinter")
    print("Et que le fichier app_nba.py existe dans le dossier code/")
    sys.exit(1)