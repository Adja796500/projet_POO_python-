# Logiciel d'analyse de données NBA

Projet POO Python — Master 1 IFOAD — Dr Delwende D. A. Sawadogo

## Description

Logiciel permettant aux managers d'équipes NBA de gérer leur effectif (joueurs,
entraîneurs), de suivre les résultats de matchs et d'analyser les statistiques
des joueurs (points, passes décisives, rebonds, minutes jouées par match).

Voir `SPECIFICATION.md` (à ajouter) pour le détail des classes et relations
(héritage, agrégation, composition).

## Source de données

Le sujet référence l'ancienne API **free-nba** de RapidAPI. Cette API a
depuis migré vers **BALLDONTLIE** (https://www.balldontlie.io), qui en est le
successeur direct et reste gratuite pour les usages de base.

**Important — limite du niveau gratuit :** l'offre gratuite donne accès aux
endpoints `teams`, `players` et `games`, mais **pas** à l'endpoint `stats`
(statistiques par match : points, passes, rebonds), réservé aux offres
payantes (à partir de 9,99 $/mois). Pour rester sur l'offre gratuite, ce
projet récupère les équipes/joueurs/matchs réels via l'API, et génère des
statistiques par match **synthétiques mais plausibles** via
`code/data_source.py::generate_synthetic_stats()`. C'est un choix
pleinement défendable dans le rapport : l'évaluation porte sur la conception
orientée objet, pas sur l'exactitude des chiffres statistiques.

## Installation

```bash
git clone <url-de-votre-depot>
cd projet-nba
python -m venv venv
source venv/bin/activate   # sous Windows : venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

1. Créez un compte gratuit sur https://app.balldontlie.io
2. Récupérez votre clé API dans les paramètres du compte
3. Collez-la dans le fichier `.env` (variable `BALLDONTLIE_API_KEY`)

## Tester la source de données

```bash
python code/test_api.py
```

Ce script vérifie que les endpoints `teams`, `players` et `games` répondent
correctement avec votre clé, et confirme que `stats` est bien bloqué sur
l'offre gratuite (comportement attendu, pas une erreur de votre part).

## Lancer le programme

```bash
python code/main.py
```

## lien github
https://github.com/Adja796500/projet_POO_python-/tree/27a98c7c384cbef5b5169a12ceaedbe8b3e9fb35/code
## Structure du dépôt

```
projet-nba/
├── README.md
├── requirements.txt
├── .env.example
└── code/
    ├── main.py            # programme principal
    ├── data_source.py     # accès API + génération de stats synthétiques
    └── test_api.py        # script de vérification de la source de données
```

(Les classes du projet — Personne, Joueur, Entraineur, Equipe, Match,
StatistiqueJoueur, Ligue — seront ajoutées dans `code/` à l'étape suivante.)
