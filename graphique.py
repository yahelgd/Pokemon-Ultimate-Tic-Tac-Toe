from tkinter import *
from tkinter import messagebox
from joueur import Joueur
from jeu import Jeu
from pokemon import Pokemon
from random import randint, choice


class Case:
    """
    Représente une case d'une mini-grille.
    - symbol : "X" ou "O" (joueur qui a posé le Pokémon en dernier)
    - pokemon : instance de Pokemon occupant la case (None si vide)
    - status : True si la case est définitivement prise (victoire sur un défenseur ou un attaquant)
               False si le Pokémon a été posé sur une case vide ou après un combat sans KO
    """
    def __init__(self):
        self.symbol = ""
        self.pokemon: Pokemon | None = None
        self.status = False  # False = pas encore définitivement gagnée

    def est_vide(self) -> bool:
        return self.pokemon is None

    def str(self) -> str:
        """
        Affichage détaillé sur la case :
        - Symbole + nom + types
        - HP actuels + Total + Niveau
        - Attaque / Défense / Sp. Att / Sp. Def
        """
        if self.pokemon is None:
            return ""

        p = self.pokemon

        sym = f"{self.symbol} " if self.symbol else ""

        # Gestion des types
        if getattr(p, "Type2", None) is None or str(p.Type2) == "nan":
            types = f"{p.Type1}"
        else:
            types = f"{p.Type1}/{p.Type2}"

        ligne1 = f"{sym}{p.name} ({types})"
        ligne2 = f"HP: {p.current_HP} | Tot: {p.Total} | Niv: {p.Level}"
        ligne3 = f"Atk: {p.Attack}  SpA: {p.SP_Attack}"
        ligne4 = f"Def: {p.Defense}  SpD: {p.SP_Defense}"

        return "\n".join([ligne1, ligne2, ligne3, ligne4])

    def attaquer_case(self, pokemon_attaquant: Pokemon, mode_special: bool, symbol: str):
        """
        Gère la logique d'attaque d'une case.

        Retourne un tuple (prise, info_retour):

        - prise : bool
            True  -> la case est définitivement prise (victoire d'un des deux)
            False -> la case n'est PAS définitivement prise (pose simple, nul, ou "rien")

        - info_retour :
            * None   -> simple pose sur une case vide (pas de combat)
            * True   -> en cas de combat avec mort : le DÉFENSEUR retourne sur son banc
            * False  -> en cas de combat avec mort : l'ATTAQUANT retourne sur son banc
            * "nul"  -> match nul : les deux reviennent au banc, la case redevient vide
            * "rien" -> aucun KO : défenseur et symbole initiaux restent en place,
                        seul l'attaquant revient sur son banc
        """

        # 1) Case vide : on pose simplement le Pokémon
        if self.est_vide():
            self.pokemon = pokemon_attaquant
            self.symbol = symbol
            # status reste False : la case n'est pas définitivement acquise
            return True, None  # la case change, mais pas de combat

        # 2) Case occupée : combat
        defenseur = self.pokemon
        resultat_combat = pokemon_attaquant.attack(defenseur, mode_special)

        victoire = (resultat_combat == 1)   # l'attaquant gagne
        defaite = (resultat_combat == -1)   # l'attaquant perd
        nul = (resultat_combat == 0)        # égalité -> les deux reviennent au banc, case vide
        rien = (resultat_combat == 2)       # aucun KO, les deux restent vivants

        # Victoire de l'attaquant : la case est définitivement prise par lui
        if victoire:
            self.pokemon = pokemon_attaquant
            self.symbol = symbol
            self.status = True
            # prise = True, info_retour = True -> le défenseur retourne sur son banc
            return True, True

        # Défaite de l'attaquant : la case est définitivement prise par le défenseur
        if defaite:
            # Le défenseur et le symbole initial restent en place
            self.pokemon = defenseur
            # symbol NE CHANGE PAS : on garde le symbole du défenseur
            self.status = True
            # prise = True, info_retour = False -> l'attaquant retourne sur son banc
            return True, False

        # Match nul : la case redevient vide, aucun joueur ne la prend
        if nul:
            self.symbol = ""
            self.pokemon = None
            self.status = False
            # prise = False, info_retour = "nul"
            return False, "nul"

        # Combat sans mort ("rien")
        if rien:
            # Le défenseur + symbole restent, case pas prise
            self.status = False
            return False, "rien"


class MorpionUltimeSimple:
    DIMENSION = 3
    SYMBOLE_NUL = 'N'  # Symbole pour marquer un match nul dans la grille globale

    def __init__(self, master, jeu: Jeu, tour: int):
        self.master = master
        master.title("Pokemon Ultimate Tic-Tac-Toe")

        # --- État du Jeu ---

        # Grille globale 3x3 : "", "X", "O" ou "N"
        self.grille_etat = [['' for _ in range(self.DIMENSION)] for _ in range(self.DIMENSION)]

        # Mini-grilles : cases[gr][gc][lr][lc] -> Case
        self.cases: list[list[list[list[Case]]]] = [
            [
                [[Case() for _ in range(self.DIMENSION)] for _ in range(self.DIMENSION)]
                for _ in range(self.DIMENSION)
            ]
            for _ in range(self.DIMENSION)
        ]

        self.tour = tour  # 0 ou 1
        self.symbol = "X" if self.tour % 2 == 0 else "O"

        self.Liste_Joueurs = [jeu.joueur1, jeu.joueur2]
        self.joueur_actuel = self.Liste_Joueurs[self.tour]
        self.mode_Jeu = jeu.mode_Jeu  # True => joueur 2 = IA
        self.prochaine_grille_forcee: tuple[int, int] | None = None  # (gr, gc) ou None

        # Boutons Tkinter : même structure que cases
        self.boutons: list[list[list[list[Button]]]] = []

        # --- Interface ---
        self.statut_label = Label(
            master,
            text=f"Joueur : {self.joueur_actuel.nom}. Toutes grilles jouables.",
            font=('Helvetica', 12, 'bold')
        )
        self.statut_label.pack(pady=5)

        self.main_frame = Frame(master, bd=3, relief="raised", bg="black")
        self.main_frame.pack(padx=5, pady=5)

        self._creer_grille_ui()
        self._mettre_en_evidence_grille(None)

        # Si on démarre en mode IA et que c'est à l'IA de jouer
        if self.mode_Jeu and self.joueur_actuel == self.Liste_Joueurs[1]:
            self.master.after(400, self.jouer_tour_ia)

    # --- Fonctions d'Interface ---

    def _creer_grille_ui(self):
        """Crée l'imbrication des Frames (grilles) et des boutons."""
        self.boutons = [
            [
                [[None for _ in range(self.DIMENSION)] for _ in range(self.DIMENSION)]
                for _ in range(self.DIMENSION)
            ]
            for _ in range(self.DIMENSION)
        ]

        for gr in range(self.DIMENSION):
            for gc in range(self.DIMENSION):

                # Création de la mini-grille
                mini_frame = Frame(self.main_frame, bd=1, relief="solid", bg="white")
                mini_frame.grid(row=gr, column=gc, padx=4, pady=4)

                for lr in range(self.DIMENSION):
                    for lc in range(self.DIMENSION):
                        btn = Button(
                            mini_frame,
                            text="",
                            font=('Helvetica', 8),
                            width=18,        # plus petit pour voir toutes les grilles
                            height=3,
                            wraplength=130,
                            justify="left",
                            command=lambda gr_=gr, gc_=gc, lr_=lr, lc_=lc:
                                self._gestionnaire_clic(gr_, gc_, lr_, lc_)
                        )
                        btn.grid(row=lr, column=lc)
                        self.boutons[gr][gc][lr][lc] = btn

    def _mettre_en_evidence_grille(self, coords_glob: tuple[int, int] | None):
        """
        Met en évidence la ou les grilles jouables.
        - coords_glob = None -> toutes les grilles non fermées sont jouables (vert clair)
        - coords_glob = (gr, gc) -> uniquement cette grille en jaune, les autres en gris clair
        """
        self.prochaine_grille_forcee = coords_glob

        for gr in range(self.DIMENSION):
            for gc in range(self.DIMENSION):
                est_fermee = self.grille_etat[gr][gc] != ''  # grille gagnée ou nulle

                if est_fermee:
                    couleur = 'gray'
                elif coords_glob is not None:
                    couleur = 'yellow' if (gr, gc) == coords_glob else 'lightgray'
                else:
                    couleur = 'lightgreen'  # coup libre

                for lr in range(self.DIMENSION):
                    for lc in range(self.DIMENSION):
                        btn = self.boutons[gr][gc][lr][lc]
                        if btn['state'] == NORMAL:
                            btn.config(bg=couleur)

    # --- Logique du Jeu ---

    def _gestionnaire_clic(self, gr: int, gc: int, lr: int, lc: int):
        """Gère toute la logique du jeu après un clic sur une case."""
        # 1. Vérification de la légalité par rapport au coup forcé
        if self.prochaine_grille_forcee is not None and (gr, gc) != self.prochaine_grille_forcee:
            messagebox.showwarning("Coup invalide", "Vous devez jouer dans la grille en surbrillance.")
            return

        case = self.cases[gr][gc][lr][lc]
        btn = self.boutons[gr][gc][lr][lc]

        # Case définitivement prise : plus de combat possible
        if case.status:
            messagebox.showwarning("Case occupée", "Cette case est définitivement prise.")
            return

        # Interdiction d'attaquer une case portant déjà le symbole du joueur actuel
        if case.symbol == self.symbol and not case.est_vide():
            messagebox.showwarning("Case alliée", "Vous ne pouvez pas attaquer votre propre case.")
            return

        # 2. Sélection du Pokémon + mode d'attaque
        if not self.mode_Jeu or self.joueur_actuel == self.Liste_Joueurs[0]:
            # Joueur humain
            resultats_selection = self.demander_pokemon(self.joueur_actuel)
            if not resultats_selection or len(resultats_selection) != 2:
                return
        else:
            # IA joueur 2
            resultats_selection = self.demander_ia()
            if not resultats_selection or len(resultats_selection) != 2:
                return

        mode_attaque = resultats_selection[0]
        indice_pokemon_choisi = resultats_selection[1]

        # On retire le Pokémon choisi du roster du joueur actuel
        pokemon_att = self.joueur_actuel.pokemons.pop(indice_pokemon_choisi)
        pokemon_def = case.pokemon  # peut être None si case vide

        # 3. Résolution de l'attaque (UN SEUL appel à attaquer_case)
        prise, info_retour = case.attaquer_case(pokemon_att, mode_attaque, self.symbol)
        joueur_adverse = self.Liste_Joueurs[(self.tour + 1) % 2]

        # 3.a. Cas d'une case initialement vide : simple pose
        if pokemon_def is None:
            # Juste poser le Pokémon attaquant, pas de retour au banc
            btn.config(text=case.str())
        else:
            # Il y a eu un COMBAT
            if prise:
                # La case devient définitivement prise (victoire d'un des deux)
                btn.config(text=case.str(), state=DISABLED, disabledforeground='black')

                # info_retour True  -> le défenseur retourne sur son banc
                # info_retour False -> l'attaquant retourne sur son banc
                if info_retour is True:
                    joueur_adverse.pokemons.append(pokemon_def)
                elif info_retour is False:
                    self.joueur_actuel.pokemons.append(pokemon_att)
            else:
                # Aucune prise définitive de la case :
                #  - "nul"  : case vidée, les deux reviennent au banc
                #  - "rien" : défenseur + symbole restent, seul l'attaquant retourne au banc
                btn.config(text=case.str())

                if info_retour == "nul":
                    self.joueur_actuel.pokemons.append(pokemon_att)
                    joueur_adverse.pokemons.append(pokemon_def)
                elif info_retour == "rien":
                    self.joueur_actuel.pokemons.append(pokemon_att)

        self.cases[gr][gc][lr][lc] = case

        # 4. Vérification de la victoire/nul LOCALE (mini-grille)
        if self._verifier_victoire_locale(gr, gc, self.symbol):
            self._desactiver_grille_complete(gr, gc)
        elif self._est_pleine_locale(gr, gc) and self.grille_etat[gr][gc] == '':
            self._marquer_grille_nulle(gr, gc)

        # 5. Vérification de la victoire / nul GLOBALE
        if self._verifier_victoire_globale(self.symbol):
            self._desactiver_tout()
            messagebox.showinfo("VICTOIRE ULTIME !", f"Le joueur {self.joueur_actuel.nom} gagne la partie !")
            self.master.destroy()
            return
        elif self._verifier_match_nul_global():
            self._desactiver_tout()
            messagebox.showinfo("Match nul ultime", "La partie se termine par un match nul ultime !")
            self.master.destroy()
            return

        # 6. Détermination de la prochaine grille (règle du coup forcé)
        next_gr, next_gc = lr, lc

        if self.grille_etat[next_gr][next_gc] != '':
            self._mettre_en_evidence_grille(None)  # coup libre
        else:
            self._mettre_en_evidence_grille((next_gr, next_gc))

        # 7. Changement de joueur
        self.tour = (self.tour + 1) % 2
        self.joueur_actuel = self.Liste_Joueurs[self.tour]
        self.symbol = "X" if self.symbol == "O" else "O"

        if self.prochaine_grille_forcee is None:
            info_grille = "Toutes grilles jouables."
        else:
            gfr, gfc = self.prochaine_grille_forcee
            info_grille = f"Vous devez jouer dans la grille ({gfr + 1}, {gfc + 1})."

        self.statut_label.config(text=f"Joueur : {self.joueur_actuel.nom}. {info_grille}")

        # 8. Si maintenant c'est au tour de l'IA, elle joue automatiquement
        if self.mode_Jeu and self.joueur_actuel == self.Liste_Joueurs[1]:
            self.master.after(400, self.jouer_tour_ia)

    # --- Fonctions de Vérification ---

    def _verifier_victoire_locale(self, gr: int, gc: int, symbole: str) -> bool:
        """Vérifie si 'symbole' a gagné la mini-grille (gr, gc)."""
        g = self.cases[gr][gc]

        lignes = [
            [(0, 0), (0, 1), (0, 2)],
            [(1, 0), (1, 1), (1, 2)],
            [(2, 0), (2, 1), (2, 2)],
            [(0, 0), (1, 0), (2, 0)],
            [(0, 1), (1, 1), (2, 1)],
            [(0, 2), (1, 2), (2, 2)],
            [(0, 0), (1, 1), (2, 2)],
            [(0, 2), (1, 1), (2, 0)],
        ]

        for ligne in lignes:
            if all(g[r][c].symbol == symbole for r, c in ligne):
                self.grille_etat[gr][gc] = symbole
                return True
        return False

    def _verifier_victoire_globale(self, symbole: str) -> bool:
        """Vérifie si 'symbole' a gagné la grille globale."""
        g = self.grille_etat

        for i in range(3):
            if all(g[i][j] == symbole for j in range(3)):
                return True

        for j in range(3):
            if all(g[i][j] == symbole for i in range(3)):
                return True

        if all(g[i][i] == symbole for i in range(3)):
            return True
        if all(g[i][2 - i] == symbole for i in range(3)):
            return True

        return False

    def _est_pleine_locale(self, gr: int, gc: int) -> bool:
        """Vérifie si la mini-grille (gr, gc) est pleine."""
        for lr in range(3):
            for lc in range(3):
                if self.cases[gr][gc][lr][lc].symbol == '':
                    return False
        return True

    def _verifier_match_nul_global(self) -> bool:
        """Vérifie si toutes les mini-grilles sont fermées (gagnées ou nulles)."""
        return all(self.grille_etat[gr][gc] != '' for gr in range(3) for gc in range(3))

    # --- Fonctions de mise à jour d'état ---

    def _marquer_grille_nulle(self, gr: int, gc: int):
        """Marque une mini-grille comme match nul et la désactive."""
        self.grille_etat[gr][gc] = self.SYMBOLE_NUL
        self._desactiver_grille_complete(gr, gc, couleur_nul='darkgoldenrod')

    def _desactiver_grille_complete(self, gr: int, gc: int, couleur_nul: str | None = None):
        """Désactive et colore une mini-grille (gagnée ou nulle)."""
        symbole = self.grille_etat[gr][gc]
        if symbole == 'X':
            couleur = 'green'
        elif symbole == 'O':
            couleur = 'red'
        elif symbole == self.SYMBOLE_NUL:
            couleur = couleur_nul if couleur_nul else 'gray'
        else:
            couleur = 'gray'

        for lr in range(3):
            for lc in range(3):
                btn = self.boutons[gr][gc][lr][lc]
                btn.config(state=DISABLED, bg=couleur, disabledforeground='white')

    def _desactiver_tout(self):
        """Désactive tous les boutons restants."""
        for gr in range(3):
            for gc in range(3):
                for lr in range(3):
                    for lc in range(3):
                        btn = self.boutons[gr][gc][lr][lc]
                        btn.config(state=DISABLED)

    # --- Fenêtre de sélection de Pokémon (humain) ---

    def demander_pokemon(self, joueur_actif: Joueur):
        """Fenêtre modale pour choisir le mode d'attaque et le Pokémon."""
        dialogue = Toplevel(self.master)
        dialogue.title(f"Sélection de Pokémon pour {joueur_actif.nom}")
        dialogue.transient(self.master)
        dialogue.grab_set()

        resultat_selection: list = []

        mode_attaque = BooleanVar(dialogue, False)  # False = normale, True = spéciale
        choix_pokemon = IntVar(dialogue, -1)

        def valider_et_fermer():
            if choix_pokemon.get() == -1:
                messagebox.showwarning("Choix incomplet", "Veuillez sélectionner un Pokémon.")
                return
            resultat_selection.append(mode_attaque.get())
            resultat_selection.append(choix_pokemon.get())
            self.joueur_actuel.pokemons.pop(choix_pokemon.get())
            dialogue.destroy()

        # F1 : mode d'attaque
        f1 = Frame(dialogue, bd=1, relief="solid", padx=10, pady=10)
        f1.pack(pady=2, padx=2)

        Label(
            f1,
            text=f"{joueur_actif.nom}, choisissez votre mode d'attaque :",
            padx=10,
            pady=10,
            font=("Helvetica", 10, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w")

        Radiobutton(f1, text="Attaque normale", variable=mode_attaque, value=False).grid(
            row=0, column=2, sticky="w", padx=10
        )
        Radiobutton(f1, text="Attaque spéciale", variable=mode_attaque, value=True).grid(
            row=0, column=3, sticky="w", padx=10
        )

        # F2 : roster de Pokémon
        f2 = Frame(dialogue, bd=2, relief="solid", padx=10, pady=10)
        f2.pack(pady=10, padx=10, fill='x')

        Label(f2, text="Choisissez votre Pokémon :", font=("Helvetica", 10, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 5)
        )

        L = joueur_actif.pokemons
        col = 0
        offset = 0
        for i in range(len(L)):
            if i == 20:
                col = 3
                offset = -20
            if i == 40:
                col = 6
                offset = -40

            label_pkmn = Label(f2, text=L[i].str())
            rd_btn_pkmn = Radiobutton(f2, variable=choix_pokemon, value=i)

            label_pkmn.grid(row=i + offset + 1, column=col, sticky="w")
            rd_btn_pkmn.grid(row=i + offset + 1, column=col + 1, sticky="w")

        # F3 : bouton de confirmation
        btn_confirmer = Button(
            f2,
            text="CONFIRMER",
            command=valider_et_fermer,
            font=("Helvetica", 14, "bold"),
            fg="white",
            bg="red",
            relief="raised",
            bd=5
        )
        btn_confirmer.grid(row=len(L) + 2, column=0, columnspan=4, pady=10)

        self.master.wait_window(dialogue)
        return resultat_selection

    # --- IA : choix du Pokémon et mode d'attaque ---

    def demander_ia(self):
        """Choix aléatoire d'un Pokémon et du mode d'attaque pour l'IA (joueur 2)."""
        joueur_actif = self.Liste_Joueurs[1]
        L = joueur_actif.pokemons
        indice = randint(0, len(L) - 1)
        modes = [True, False]  # True = spéciale, False = normale
        mode_attaque = modes[randint(0, 1)]
        joueur_actif = self.Liste_Joueurs[1].pokemons.pop(indice)
        return [mode_attaque, indice]

    # --- IA : choix de la case pour jouer ---

    def choisir_case_aleatoire(self):
        """Retourne (gr, gc, lr, lc) d'une case jouable aléatoire pour le joueur actuel."""
        cases_possibles = []

        # Si coup forcé → on ne regarde qu'une seule mini-grille
        if self.prochaine_grille_forcee is not None:
            gr_forc, gc_forc = self.prochaine_grille_forcee
            for lr in range(3):
                for lc in range(3):
                    case = self.cases[gr_forc][gc_forc][lr][lc]
                    if not case.status and (case.est_vide() or case.symbol != self.symbol):
                        cases_possibles.append((gr_forc, gc_forc, lr, lc))
        else:
            # Sinon toutes les mini-grilles ouvertes
            for gr in range(3):
                for gc in range(3):
                    if self.grille_etat[gr][gc] != '':
                        continue  # grille fermée

                    for lr in range(3):
                        for lc in range(3):
                            case = self.cases[gr][gc][lr][lc]
                            if not case.status and (case.est_vide() or case.symbol != self.symbol):
                                cases_possibles.append((gr, gc, lr, lc))

        if not cases_possibles:
            return None

        return choice(cases_possibles)

    # --- IA : jouer un tour complet ---

    def jouer_tour_ia(self):


        choix = self.choisir_case_aleatoire()

        gr, gc, lr, lc = choix
        # On réutilise toute la logique normale
        self._gestionnaire_clic(gr, gc, lr, lc)


