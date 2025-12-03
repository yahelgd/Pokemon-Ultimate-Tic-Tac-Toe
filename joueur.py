from tkinter import *
from pokemon import Pokemon
class Joueur:
    def __init__(self, nom,estHumain):
        self.nom = nom
        self.pokemons =[]
        self.estHumain=estHumain
    def ajouter_pokemon(self,pokemon):
        self.pokemons.append(pokemon)
    def demander_pokemon(self):

        root = Tk()
        # Création de la liste conteneur pour stocker le résultat de la configuration
        resultat_selection = []
        
        # Inversion des valeurs par défaut pour une logique plus claire
        mode_attaque = BooleanVar(root, False) 
        choix_pokemon = IntVar(root, -1) 
        
        root.title(f"Sélection de Pokémon pour {self.nom}")
        
        # --- Fonction de validation ---
        # Utilisée par le bouton pour garantir que la fenêtre se ferme correctement.
        def valider_et_fermer():
            # Stocke le résultat dans la liste conteneur
            resultat_selection.append(mode_attaque.get())
            resultat_selection.append(choix_pokemon.get())
            root.destroy()
        # ----------------------------

        # --- F1 : MODE D'ATTAQUE ---
        f1 = Frame(root, bd=1, relief="solid", padx=10, pady=10)
        f1.pack(pady=5, padx=5)
        
        label_choix_mode = Label(f1, text=f"{self.nom}, choisissez votre mode d'attaque :", padx=10, pady=10, font=("Helvetica", 10, "bold"))
        label_choix_mode.grid(row=0, column=0, columnspan=2, sticky="w")
        
        # Attaque Normale (value=False si True est Spéciale)
        rd_btn_normale = Radiobutton(f1, text="Attaque Normale", variable=mode_attaque, value=False)
        rd_btn_normale.grid(row=0, column=2, sticky="w", padx=10)
        
        # Attaque Spéciale (value=True)
        rd_btn_speciale = Radiobutton(f1, text="Attaque Spéciale", variable=mode_attaque, value=True)
        rd_btn_speciale.grid(row=0, column=3, sticky="w", padx=10)

        # --- F2 : ROSTER DE POKÉMON ---
        f2 = Frame(root, bd=1, relief="solid", padx=10, pady=10)
        f2.pack(pady=10, padx=10, fill='x')
        
        Label(f2, text="Choisissez votre Pokémon :", font=("Helvetica", 10, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 5))

        L = self.pokemons
        col=0
        offset=0
        for i in range(len(L)):
  
            
            if i==20:
                 col=3
                 offset=-20
            if i==40:
                 col=6
                 offset=-40
                
            
            label_pkmn = Label(f2, text=L[i].str())
            
            # Utilisation de l'index comme valeur de Radiobutton
            rd_btn_pkmn = Radiobutton(f2, variable=choix_pokemon, value=i)
            
            label_pkmn.grid(row=i+offset+ 1, column=col, sticky="w")
            rd_btn_pkmn.grid(row=i + offset+1, column=col+1, sticky="w")
            
        # --- F3 : BOUTON DE VALIDATION ---
        f3 = Frame(root, padx=10, pady=10)
        f3.pack(pady=10)
        
        Button(
            f3,
            text="Valider la sélection",
            command=valider_et_fermer, # Correction 5 : Appel à la fonction qui gère la fermeture
            font=("Helvetica", 12, "bold"),
            bg="lightgreen"
        ).pack()

        # Attendre la destruction de la fenêtre pour récupérer les résultats
        root.wait_window(root)
        
        # Retourne [mode_attaque (True/False), index_pokemon (int)]
        return resultat_selection




   
    

    

