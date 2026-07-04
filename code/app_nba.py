"""
Interface graphique moderne pour l'analyse NBA
Utilise CustomTkinter pour un design élégant et ergonomique
"""

import os
import sys
import random
from datetime import datetime, timedelta
import customtkinter as ctk

from data_source import NBADataSource
from ligue import Ligue
from entraineur import Entraineur
from equipe import Equipe
from joueur import Joueur
from match import Match
from statistique_joueur import StatistiqueJoueur

# Configuration du thème CustomTkinter - MODE CLAIR
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class NBAAnalysisApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🏀 NBA Analysis Pro")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)

        # Variables
        self.ligue = None
        self.joueurs_map = {}
        self.current_frame = None

        # Charger les données
        self.show_loading_screen()
        self.load_data()

        # Créer l'interface principale
        self.create_widgets()

    def show_loading_screen(self):
        """Affiche un écran de chargement"""
        self.loading_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        self.loading_frame.pack(expand=True, fill="both")

        ctk.CTkLabel(
            self.loading_frame,
            text="🏀 NBA Analysis Pro",
            font=ctk.CTkFont(size=40, weight="bold"),
            text_color="#1a1a2e"
        ).pack(pady=50)

        ctk.CTkLabel(
            self.loading_frame,
            text="Chargement des données NBA...",
            font=ctk.CTkFont(size=20),
            text_color="#2d3436"
        ).pack(pady=20)

        self.progress_bar = ctk.CTkProgressBar(
            self.loading_frame,
            width=400,
            height=15,
            progress_color="#0984e3"
        )
        self.progress_bar.pack(pady=30)
        self.progress_bar.set(0)

    def load_data(self):
        """Charge les données NBA"""
        api_key = os.environ.get("BALLDONTLIE_API_KEY")
        if not api_key:
            from tkinter import messagebox
            messagebox.showerror("Erreur", "BALLDONTLIE_API_KEY non définie dans .env")
            sys.exit(1)

        source = NBADataSource(api_key=api_key)

        # Mettre à jour la progression
        self.progress_bar.set(0.3)
        self.root.update()

        # Charger la ligue
        self.ligue, self.joueurs_map = self.charger_ligue_progress(source)

        self.progress_bar.set(1.0)
        self.root.update()

        # Supprimer l'écran de chargement
        self.loading_frame.destroy()

    def charger_ligue_progress(self, source):
        """Version avec progression du chargement"""
        ligue = Ligue("NBA")

        # Chargement des équipes
        teams_data = source.get_teams()
        equipes_map = {}
        for t in teams_data:
            coach = Entraineur(
                nom="Coach", prenom=t["full_name"].split()[0],
                date_naissance=datetime(1970, 1, 1).date(),
                nationalite="USA",
                annees_experience=10
            )
            eq = Equipe(nom=t["full_name"], ville=t["city"], entraineur=coach)
            equipes_map[t["id"]] = eq
            ligue.ajouter_equipe(eq)

        self.progress_bar.set(0.5)
        self.root.update()

        # Chargement des joueurs
        joueurs_map = {}
        players = source.get_players(per_page=25)
        for p in players:
            team_id = p.get("team", {}).get("id")
            if not team_id or team_id not in equipes_map:
                continue
            poste_raw = p.get("position") or "G"
            poste = poste_raw[0] if poste_raw else "G"
            debut = datetime(p.get("draft_year") or 2015, 10, 1).date()
            j = Joueur(
                nom=p.get("last_name", "Inconnu"),
                prenom=p.get("first_name", ""),
                date_naissance=datetime(1995, 1, 1).date(),
                nationalite=p.get("country") or "USA",
                poste=poste,
                taille=1.98,
                numero=str(p.get("jersey_number") or "0"),
                debut_nba=debut,
            )
            joueurs_map[p["id"]] = j
            equipes_map[team_id].ajouter_joueur(j)

        self.progress_bar.set(0.7)
        self.root.update()

        # Chargement des matchs
        games_data = source.get_games(seasons=[2024], per_page=25)

        # Si pas de matchs, créer des données de test
        if not games_data:
            print("Aucun match trouvé, création de données de test...")
            games_data = self.create_test_games(equipes_map)

        for g in games_data:
            dom_id = g.get("home_team", {}).get("id")
            ext_id = g.get("visitor_team", {}).get("id")
            if dom_id not in equipes_map or ext_id not in equipes_map:
                continue
            date_match = datetime.strptime(g["date"][:10], "%Y-%m-%d").date()
            m = Match(
                game_id=g["id"],
                date_match=date_match,
                equipe_domicile=equipes_map[dom_id],
                equipe_exterieur=equipes_map[ext_id],
                score_domicile=g.get("home_team_score", 0),
                score_exterieur=g.get("visitor_team_score", 0),
            )
            if m.score_domicile > 0 or m.score_exterieur > 0:
                m.enregistrer_score(m.score_domicile, m.score_exterieur)
            ligue.ajouter_match(m)

            # Ajouter des statistiques aux joueurs
            for j_id, joueur in joueurs_map.items():
                stat_data = NBADataSource.generate_synthetic_stats(
                    player_id=j_id, game_id=g["id"], poste=joueur.poste
                )
                joueur.ajouter_statistique(StatistiqueJoueur(
                    game_id=g["id"],
                    points=stat_data["points"],
                    passes=stat_data["passes"],
                    rebonds=stat_data["rebonds"],
                    minutes_jouees=stat_data["minutes_jouees"],
                ))

        self.progress_bar.set(0.9)
        self.root.update()

        return ligue, joueurs_map

    def create_test_games(self, equipes_map):
        """Crée des matchs de test pour démonstration"""
        test_games = []
        team_ids = list(equipes_map.keys())
        start_date = datetime(2024, 10, 22)  # Début de saison NBA

        for i in range(30):  # 30 matchs de test
            # Sélectionner deux équipes différentes
            dom_id, ext_id = random.sample(team_ids, 2)

            # Générer des scores aléatoires
            dom_score = random.randint(95, 125)
            ext_score = random.randint(85, 120)

            game_date = start_date + timedelta(days=i*3)  # Un match tous les 3 jours

            test_games.append({
                "id": 1000 + i,
                "date": game_date.strftime("%Y-%m-%d"),
                "home_team": {"id": dom_id},
                "visitor_team": {"id": ext_id},
                "home_team_score": dom_score,
                "visitor_team_score": ext_score,
            })

        return test_games

    def create_widgets(self):
        """Crée l'interface utilisateur"""
        # Frame principale avec sidebar
        self.main_container = ctk.CTkFrame(
            self.root,
            fg_color="#f0f2f5"
        )
        self.main_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Sidebar
        self.create_sidebar()

        # Zone de contenu principal
        self.content_frame = ctk.CTkFrame(
            self.main_container,
            fg_color="#f0f2f5"
        )
        self.content_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))

        # Afficher le tableau de bord par défaut
        self.show_dashboard()

    def create_sidebar(self):
        """Crée la barre latérale"""
        sidebar = ctk.CTkFrame(
            self.main_container,
            width=250,
            corner_radius=10,
            fg_color="white",
            border_width=1,
            border_color="#e1e8ed"
        )
        sidebar.pack(side="left", fill="y", padx=(0, 10))
        sidebar.pack_propagate(False)

        # Logo
        ctk.CTkLabel(
            sidebar,
            text="🏀 NBA Pro",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#1a1a2e"
        ).pack(pady=(30, 40))

        # Boutons de navigation
        nav_items = [
            ("📊 Tableau de bord", self.show_dashboard),
            ("🏆 Équipes", self.show_teams),
            ("👤 Joueurs", self.show_players),
            ("📈 Classement", self.show_standings),
            ("🏅 Top Marqueurs", self.show_top_scorers),
            ("📅 Matchs", self.show_games),
            ("🔍 Recherche", self.show_search),
        ]

        for text, command in nav_items:
            btn = ctk.CTkButton(
                sidebar,
                text=text,
                command=command,
                height=45,
                corner_radius=8,
                font=ctk.CTkFont(size=14),
                anchor="w",
                fg_color="transparent",
                text_color="#2d3436",
                hover_color="#e8f0fe"
            )
            btn.pack(fill="x", padx=15, pady=5)

        # Footer
        ctk.CTkLabel(
            sidebar,
            text="NBA Analysis Pro v1.0",
            font=ctk.CTkFont(size=10),
            text_color="#95a5a6"
        ).pack(side="bottom", pady=20)

    def clear_content(self):
        """Efface le contenu actuel"""
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color="#f0f2f5"
        )
        self.current_frame.pack(fill="both", expand=True)

    def show_dashboard(self):
        """Affiche le tableau de bord"""
        self.clear_content()

        ctk.CTkLabel(
            self.current_frame,
            text="📊 Tableau de Bord NBA",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#1a1a2e"
        ).pack(pady=20)

        # Statistiques rapides avec couleurs
        stats_frame = ctk.CTkFrame(self.current_frame, fg_color="#f0f2f5")
        stats_frame.pack(fill="x", padx=20, pady=20)

        stats_data = [
            ("🏀 Équipes", len(self.ligue.equipes), "#3498db", "white"),
            ("👤 Joueurs", len(self.joueurs_map), "#2ecc71", "white"),
            ("📅 Matchs", len(self.ligue.matchs), "#e74c3c", "white"),
            ("⭐ Stars", self.get_stars_count(), "#f39c12", "white"),
        ]

        for i, (label, value, color, text_color) in enumerate(stats_data):
            card = ctk.CTkFrame(
                stats_frame,
                fg_color=color,
                corner_radius=12,
                height=120
            )
            card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            card.grid_propagate(False)

            ctk.CTkLabel(
                card,
                text=str(value),
                font=ctk.CTkFont(size=36, weight="bold"),
                text_color=text_color
            ).pack(pady=(20, 5))

            ctk.CTkLabel(
                card,
                text=label,
                font=ctk.CTkFont(size=14),
                text_color=text_color
            ).pack(pady=(0, 20))

            stats_frame.grid_columnconfigure(i, weight=1)

        # Top 5 marqueurs
        top_frame = ctk.CTkFrame(self.current_frame, fg_color="white", corner_radius=12)
        top_frame.pack(fill="x", padx=20, pady=20)

        ctk.CTkLabel(
            top_frame,
            text="🏅 Top 5 Marqueurs",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#1a1a2e"
        ).pack(pady=10)

        top_players = self.ligue.top_marqueurs(5)
        for i, player in enumerate(top_players, 1):
            row = ctk.CTkFrame(top_frame, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=2)

            # Couleur pour le classement
            colors = ["#f39c12", "#bdc3c7", "#cd7f32", "#3498db", "#2ecc71"]
            color = colors[i-1] if i-1 < len(colors) else "#95a5a6"

            ctk.CTkLabel(
                row,
                text=f"#{i}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=color,
                width=30
            ).pack(side="left", padx=5)

            ctk.CTkLabel(
                row,
                text=f"{player.prenom} {player.nom}",
                font=ctk.CTkFont(size=14),
                text_color="#2d3436",
                width=200,
                anchor="w"
            ).pack(side="left", padx=10)

            avg_pts = player.moyenne_points() if hasattr(player, 'moyenne_points') else 0
            ctk.CTkLabel(
                row,
                text=f"⭐ {avg_pts:.1f} pts/match",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=color
            ).pack(side="right", padx=10)

    def get_stars_count(self):
        """Compte les joueurs avec plus de 20 pts/match"""
        count = 0
        for player in self.joueurs_map.values():
            if hasattr(player, 'moyenne_points') and player.moyenne_points() > 20:
                count += 1
        return count

    def show_teams(self):
        """Affiche toutes les équipes"""
        self.clear_content()

        ctk.CTkLabel(
            self.current_frame,
            text="🏆 Équipes NBA",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#1a1a2e"
        ).pack(pady=20)

        scroll_frame = ctk.CTkScrollableFrame(
            self.current_frame,
            fg_color="transparent"
        )
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)

        row = 0
        col = 0
        colors = ["#3498db", "#2ecc71", "#e74c3c", "#f39c12", "#9b59b6", "#1abc9c", "#e67e22", "#e74c3c"]

        for idx, team in enumerate(sorted(self.ligue.equipes, key=lambda x: x.nom)):
            color = colors[idx % len(colors)]
            card = ctk.CTkFrame(
                scroll_frame,
                width=250,
                height=120,
                corner_radius=12,
                fg_color="white",
                border_width=1,
                border_color="#e1e8ed"
            )
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

            # En-tête coloré
            header = ctk.CTkFrame(
                card,
                fg_color=color,
                height=40,
                corner_radius=12
            )
            header.pack(fill="x", pady=(0, 10))
            header.pack_propagate(False)

            ctk.CTkLabel(
                header,
                text=f"🏀 {team.nom[:20]}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="white"
            ).pack(pady=8)

            ctk.CTkLabel(
                card,
                text=f"📍 {team.ville}",
                font=ctk.CTkFont(size=12),
                text_color="#2d3436"
            ).pack()

            win_pct = (team.victoires / (team.victoires + team.defaites) * 100) if (team.victoires + team.defaites) > 0 else 0
            bilan_text = team.bilan()
            bilan_color = "#2ecc71" if win_pct >= 50 else "#e74c3c"

            ctk.CTkLabel(
                card,
                text=f"📊 {bilan_text}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=bilan_color
            ).pack(pady=5)

            ctk.CTkLabel(
                card,
                text=f"👤 {len(team.effectif())} joueurs",
                font=ctk.CTkFont(size=12),
                text_color="#95a5a6"
            ).pack()

            col += 1
            if col >= 3:
                col = 0
                row += 1

        for i in range(3):
            scroll_frame.grid_columnconfigure(i, weight=1)

    def show_players(self):
        """Affiche la liste des joueurs"""
        self.clear_content()

        ctk.CTkLabel(
            self.current_frame,
            text="👤 Joueurs NBA",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#1a1a2e"
        ).pack(pady=20)

        table_frame = ctk.CTkScrollableFrame(
            self.current_frame,
            fg_color="white",
            corner_radius=12
        )
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        headers = ["Nom", "Prénom", "Poste", "Taille", "Numéro", "Points/Match"]
        for i, header in enumerate(headers):
            ctk.CTkLabel(
                table_frame,
                text=header,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#1a1a2e"
            ).grid(row=0, column=i, padx=10, pady=5, sticky="w")

        row = 1
        for player in list(self.joueurs_map.values())[:50]:
            ctk.CTkLabel(
                table_frame,
                text=player.nom,
                text_color="#2d3436"
            ).grid(row=row, column=0, padx=10, pady=2, sticky="w")

            ctk.CTkLabel(
                table_frame,
                text=player.prenom,
                text_color="#2d3436"
            ).grid(row=row, column=1, padx=10, pady=2, sticky="w")

            ctk.CTkLabel(
                table_frame,
                text=player.poste,
                text_color="#2d3436"
            ).grid(row=row, column=2, padx=10, pady=2, sticky="w")

            ctk.CTkLabel(
                table_frame,
                text=f"{player.taille:.2f}m",
                text_color="#2d3436"
            ).grid(row=row, column=3, padx=10, pady=2, sticky="w")

            ctk.CTkLabel(
                table_frame,
                text=f"#{player.numero}",
                text_color="#2d3436"
            ).grid(row=row, column=4, padx=10, pady=2, sticky="w")

            avg_pts = player.moyenne_points() if hasattr(player, 'moyenne_points') else 0
            ctk.CTkLabel(
                table_frame,
                text=f"{avg_pts:.1f}",
                text_color="#f39c12",
                font=ctk.CTkFont(weight="bold")
            ).grid(row=row, column=5, padx=10, pady=2, sticky="w")
            row += 1

        if len(self.joueurs_map) > 50:
            ctk.CTkLabel(
                table_frame,
                text=f"... et {len(self.joueurs_map) - 50} autres joueurs",
                font=ctk.CTkFont(size=12),
                text_color="#95a5a6"
            ).grid(row=row, column=0, columnspan=6, pady=10)

    def show_standings(self):
        """Affiche le classement"""
        self.clear_content()

        ctk.CTkLabel(
            self.current_frame,
            text="📈 Classement NBA",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#1a1a2e"
        ).pack(pady=20)

        standings_frame = ctk.CTkScrollableFrame(
            self.current_frame,
            fg_color="white",
            corner_radius=12
        )
        standings_frame.pack(fill="both", expand=True, padx=20, pady=10)

        headers = ["#", "Équipe", "Ville", "Victoires", "Défaites", "% Victoires"]
        for i, header in enumerate(headers):
            ctk.CTkLabel(
                standings_frame,
                text=header,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#1a1a2e"
            ).grid(row=0, column=i, padx=10, pady=10, sticky="w")

        sorted_teams = sorted(
            self.ligue.equipes,
            key=lambda x: (x.victoires / (x.victoires + x.defaites) if (x.victoires + x.defaites) > 0 else 0),
            reverse=True
        )

        for i, team in enumerate(sorted_teams[:20], 1):
            win_pct = (team.victoires / (team.victoires + team.defaites) * 100) if (team.victoires + team.defaites) > 0 else 0

            # Couleurs pour le classement
            if i <= 3:
                rank_color = "#f39c12"
            elif i <= 8:
                rank_color = "#3498db"
            else:
                rank_color = "#2d3436"

            color = "green" if win_pct >= 50 else "red"

            ctk.CTkLabel(
                standings_frame,
                text=str(i),
                text_color=rank_color,
                font=ctk.CTkFont(weight="bold" if i <= 3 else "normal")
            ).grid(row=i, column=0, padx=10, pady=2, sticky="w")

            ctk.CTkLabel(
                standings_frame,
                text=team.nom[:20],
                text_color="#2d3436"
            ).grid(row=i, column=1, padx=10, pady=2, sticky="w")

            ctk.CTkLabel(
                standings_frame,
                text=team.ville,
                text_color="#2d3436"
            ).grid(row=i, column=2, padx=10, pady=2, sticky="w")

            ctk.CTkLabel(
                standings_frame,
                text=str(team.victoires),
                text_color="#2ecc71",
                font=ctk.CTkFont(weight="bold")
            ).grid(row=i, column=3, padx=10, pady=2, sticky="w")

            ctk.CTkLabel(
                standings_frame,
                text=str(team.defaites),
                text_color="#e74c3c",
                font=ctk.CTkFont(weight="bold")
            ).grid(row=i, column=4, padx=10, pady=2, sticky="w")

            ctk.CTkLabel(
                standings_frame,
                text=f"{win_pct:.1f}%",
                text_color=color,
                font=ctk.CTkFont(weight="bold")
            ).grid(row=i, column=5, padx=10, pady=2, sticky="w")

    def show_top_scorers(self):
        """Affiche les top marqueurs"""
        self.clear_content()

        ctk.CTkLabel(
            self.current_frame,
            text="🏅 Top 10 Marqueurs",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#1a1a2e"
        ).pack(pady=20)

        top_frame = ctk.CTkScrollableFrame(
            self.current_frame,
            fg_color="white",
            corner_radius=12
        )
        top_frame.pack(fill="both", expand=True, padx=20, pady=10)

        headers = ["#", "Joueur", "Équipe", "Points/Match", "Total Points"]
        for i, header in enumerate(headers):
            ctk.CTkLabel(
                top_frame,
                text=header,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#1a1a2e"
            ).grid(row=0, column=i, padx=10, pady=10, sticky="w")

        # Utiliser la méthode top_marqueurs de la ligue
        top_players = self.ligue.top_marqueurs(10)
        medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
        colors = ["#f39c12", "#bdc3c7", "#cd7f32", "#3498db", "#2ecc71",
                  "#9b59b6", "#e67e22", "#1abc9c", "#e74c3c", "#95a5a6"]

        if not top_players:
            ctk.CTkLabel(
                top_frame,
                text="Aucune donnée de statistiques disponible",
                font=ctk.CTkFont(size=14),
                text_color="#95a5a6"
            ).grid(row=1, column=0, columnspan=5, pady=20)
            return

        for i, player in enumerate(top_players, 1):
            # Trouver l'équipe du joueur
            team_name = "N/A"
            for team in self.ligue.equipes:
                if player in team.effectif():
                    team_name = team.nom
                    break

            total_pts = sum(stat.points for stat in player.statistiques) if hasattr(player, 'statistiques') else 0
            avg_pts = player.moyenne_points() if hasattr(player, 'moyenne_points') else 0

            # Couleur selon le rang
            color = colors[i-1] if i-1 < len(colors) else "#2d3436"

            # Afficher avec médailles pour le top 3
            medal_icon = medals[i-1] if i <= len(medals) else f"#{i}"

            ctk.CTkLabel(
                top_frame,
                text=medal_icon,
                font=ctk.CTkFont(size=16)
            ).grid(row=i, column=0, padx=10, pady=5)

            ctk.CTkLabel(
                top_frame,
                text=f"{player.prenom} {player.nom}",
                font=ctk.CTkFont(size=14, weight="bold" if i <= 3 else "normal"),
                text_color=color
            ).grid(row=i, column=1, padx=10, pady=5, sticky="w")

            ctk.CTkLabel(
                top_frame,
                text=team_name[:20],
                text_color="#2d3436"
            ).grid(row=i, column=2, padx=10, pady=5, sticky="w")

            ctk.CTkLabel(
                top_frame,
                text=f"{avg_pts:.1f}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=color
            ).grid(row=i, column=3, padx=10, pady=5, sticky="w")

            ctk.CTkLabel(
                top_frame,
                text=str(total_pts),
                text_color="#2d3436"
            ).grid(row=i, column=4, padx=10, pady=5, sticky="w")

    def show_games(self):
        """Affiche les matchs"""
        self.clear_content()

        ctk.CTkLabel(
            self.current_frame,
            text="📅 Derniers Matchs",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#1a1a2e"
        ).pack(pady=20)

        games_frame = ctk.CTkScrollableFrame(
            self.current_frame,
            fg_color="transparent"
        )
        games_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Vérifier s'il y a des matchs
        if not self.ligue.matchs:
            # Afficher un message informatif
            info_frame = ctk.CTkFrame(
                games_frame,
                fg_color="white",
                corner_radius=12
            )
            info_frame.pack(fill="both", expand=True, padx=20, pady=50)

            ctk.CTkLabel(
                info_frame,
                text="📭 Aucun match disponible",
                font=ctk.CTkFont(size=20, weight="bold"),
                text_color="#1a1a2e"
            ).pack(pady=20)

            ctk.CTkLabel(
                info_frame,
                text="Les données de matchs n'ont pas pu être chargées.\n"
                     "Vérifiez votre connexion API ou les paramètres de saison.",
                font=ctk.CTkFont(size=14),
                text_color="#95a5a6",
                justify="center"
            ).pack(pady=10)

            ctk.CTkButton(
                info_frame,
                text="🔄 Recharger les données",
                command=self.reload_games,
                fg_color="#3498db",
                hover_color="#2980b9",
                text_color="white",
                height=40,
                font=ctk.CTkFont(size=14)
            ).pack(pady=20)
            return

        # Afficher les matchs
        for match in self.ligue.matchs[:30]:
            card = ctk.CTkFrame(
                games_frame,
                height=60,
                fg_color="white",
                corner_radius=8,
                border_width=1,
                border_color="#e1e8ed"
            )
            card.pack(fill="x", pady=5)

            # Date du match
            ctk.CTkLabel(
                card,
                text=match.date.strftime("%d/%m/%Y"),
                font=ctk.CTkFont(size=12),
                text_color="#95a5a6",
                width=100
            ).pack(side="left", padx=10)

            # Score
            if match.score_domicile > 0 or match.score_exterieur > 0:
                # Déterminer le vainqueur
                if match.score_domicile > match.score_exterieur:
                    color = "#2ecc71"
                    dom_style = "bold"
                    ext_style = "normal"
                elif match.score_domicile < match.score_exterieur:
                    color = "#e74c3c"
                    dom_style = "normal"
                    ext_style = "bold"
                else:
                    color = "#f39c12"
                    dom_style = "normal"
                    ext_style = "normal"

                # Afficher le score avec l'équipe gagnante en gras
                score_frame = ctk.CTkFrame(card, fg_color="transparent")
                score_frame.pack(side="left", padx=20)

                ctk.CTkLabel(
                    score_frame,
                    text=f"{match.equipe_domicile.nom[:15]}",
                    font=ctk.CTkFont(size=14, weight=dom_style),
                    text_color=color if dom_style == "bold" else "#2d3436"
                ).pack(side="left")

                ctk.CTkLabel(
                    score_frame,
                    text=f" {match.score_domicile} - {match.score_exterieur} ",
                    font=ctk.CTkFont(size=16, weight="bold"),
                    text_color=color
                ).pack(side="left")

                ctk.CTkLabel(
                    score_frame,
                    text=f"{match.equipe_exterieur.nom[:15]}",
                    font=ctk.CTkFont(size=14, weight=ext_style),
                    text_color=color if ext_style == "bold" else "#2d3436"
                ).pack(side="left")

                # Ajouter une indication du vainqueur
                winner = match.vainqueur()
                if winner:
                    ctk.CTkLabel(
                        card,
                        text="🏆",
                        font=ctk.CTkFont(size=16),
                        text_color=color
                    ).pack(side="right", padx=10)
            else:
                # Match non joué
                ctk.CTkLabel(
                    card,
                    text=f"{match.equipe_domicile.nom[:15]} vs {match.equipe_exterieur.nom[:15]}",
                    font=ctk.CTkFont(size=14),
                    text_color="#2d3436"
                ).pack(side="left", padx=20)

                ctk.CTkLabel(
                    card,
                    text="📅 À venir",
                    font=ctk.CTkFont(size=12, weight="bold"),
                    text_color="#3498db"
                ).pack(side="right", padx=10)

    def reload_games(self):
        """Recharge les données des matchs"""
        from tkinter import messagebox
        messagebox.showinfo("Info", "Fonctionnalité de rechargement à implémenter")

    def show_search(self):
        """Affiche la recherche avancée"""
        self.clear_content()

        ctk.CTkLabel(
            self.current_frame,
            text="🔍 Recherche Avancée",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#1a1a2e"
        ).pack(pady=20)

        search_frame = ctk.CTkFrame(
            self.current_frame,
            fg_color="white",
            corner_radius=12
        )
        search_frame.pack(fill="x", padx=20, pady=20)

        ctk.CTkLabel(
            search_frame,
            text="Nom du joueur:",
            font=ctk.CTkFont(size=14),
            text_color="#2d3436"
        ).pack(pady=5)

        entry = ctk.CTkEntry(
            search_frame,
            width=400,
            placeholder_text="Ex: James, Curry, Durant...",
            border_color="#3498db",
            fg_color="#f8f9fa",
            text_color="#2d3436"
        )
        entry.pack(pady=5)

        result_frame = ctk.CTkScrollableFrame(
            self.current_frame,
            fg_color="transparent"
        )
        result_frame.pack(fill="both", expand=True, padx=20, pady=10)

        def search_player():
            for widget in result_frame.winfo_children():
                widget.destroy()

            name = entry.get().strip()
            if not name:
                ctk.CTkLabel(
                    result_frame,
                    text="Veuillez entrer un nom",
                    text_color="#95a5a6"
                ).pack(pady=20)
                return

            found = []
            for player in self.joueurs_map.values():
                if name.lower() in player.nom.lower() or name.lower() in player.prenom.lower():
                    found.append(player)

            if not found:
                ctk.CTkLabel(
                    result_frame,
                    text=f"Aucun joueur trouvé pour '{name}'",
                    font=ctk.CTkFont(size=14),
                    text_color="#e74c3c"
                ).pack(pady=20)
                return

            ctk.CTkLabel(
                result_frame,
                text=f"{len(found)} joueur(s) trouvé(s)",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#2ecc71"
            ).pack(pady=10)

            for player in found[:20]:
                card = ctk.CTkFrame(
                    result_frame,
                    fg_color="white",
                    corner_radius=8,
                    border_width=1,
                    border_color="#e1e8ed"
                )
                card.pack(fill="x", pady=5, padx=10)

                avg_pts = player.moyenne_points() if hasattr(player, 'moyenne_points') else 0
                info = f"{player.prenom} {player.nom} | {player.poste} | #{player.numero} | {avg_pts:.1f} pts/match"
                ctk.CTkLabel(
                    card,
                    text=info,
                    font=ctk.CTkFont(size=14),
                    text_color="#2d3436"
                ).pack(side="left", padx=10)

                def show_details(p=player):
                    self.show_player_details(p)

                ctk.CTkButton(
                    card,
                    text="Détails",
                    command=show_details,
                    width=80,
                    height=25,
                    fg_color="#3498db",
                    hover_color="#2980b9",
                    text_color="white"
                ).pack(side="right", padx=10)

        ctk.CTkButton(
            search_frame,
            text="🔍 Rechercher",
            command=search_player,
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color="#3498db",
            hover_color="#2980b9",
            text_color="white"
        ).pack(pady=10)

    def show_player_details(self, player):
        """Affiche les détails d'un joueur"""
        detail_window = ctk.CTkToplevel(self.root)
        detail_window.title(f"👤 {player.prenom} {player.nom}")
        detail_window.geometry("500x400")
        detail_window.grab_set()
        detail_window.configure(fg_color="#f0f2f5")

        info_frame = ctk.CTkFrame(
            detail_window,
            fg_color="white",
            corner_radius=12
        )
        info_frame.pack(fill="x", padx=20, pady=20)

        ctk.CTkLabel(
            info_frame,
            text=f"🏀 {player.prenom} {player.nom}",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#1a1a2e"
        ).pack(pady=10)

        avg_pts = player.moyenne_points() if hasattr(player, 'moyenne_points') else 0
        stats = [
            ("Poste", player.poste),
            ("Numéro", f"#{player.numero}"),
            ("Taille", f"{player.taille:.2f}m"),
            ("Points/Match", f"{avg_pts:.1f}"),
            ("Total matchs", str(len(player.statistiques)) if hasattr(player, 'statistiques') else "0"),
        ]

        for label, value in stats:
            row = ctk.CTkFrame(info_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(
                row,
                text=label,
                font=ctk.CTkFont(size=12),
                text_color="#2d3436",
                width=120
            ).pack(side="left", padx=10)
            ctk.CTkLabel(
                row,
                text=value,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#1a1a2e"
            ).pack(side="left")

        if hasattr(player, 'statistiques') and player.statistiques:
            last_stats = player.statistiques[-1]
            ctk.CTkLabel(
                detail_window,
                text="📊 Dernières statistiques",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color="#1a1a2e"
            ).pack(pady=10)

            stats_frame = ctk.CTkFrame(
                detail_window,
                fg_color="white",
                corner_radius=12
            )
            stats_frame.pack(fill="x", padx=20)

            stat_items = [
                ("Points", last_stats.points, "#f39c12"),
                ("Passes", last_stats.passes, "#3498db"),
                ("Rebonds", last_stats.rebonds, "#2ecc71"),
                ("Minutes", last_stats.minutes_jouees, "#9b59b6"),
            ]

            for label, value, color in stat_items:
                row = ctk.CTkFrame(stats_frame, fg_color="transparent")
                row.pack(fill="x", pady=2)
                ctk.CTkLabel(
                    row,
                    text=label,
                    width=100,
                    text_color="#2d3436"
                ).pack(side="left", padx=10)
                ctk.CTkLabel(
                    row,
                    text=str(value),
                    font=ctk.CTkFont(weight="bold"),
                    text_color=color
                ).pack(side="left")


def main():
    """Point d'entrée de l'application"""
    root = ctk.CTk()
    app = NBAAnalysisApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()