from tkinter import *


def configuration_jeu():
    root = Tk()
    choix_mode = BooleanVar(root, False)
    choix_premier_joueur = IntVar(root, value=1)
    nom_joueur_1 = StringVar(root, value="Joueur 1")
    nom_joueur_2 = StringVar(root, value="Joueur 2")
    root.title("Pokemon Tic Tac Toe")
    def fermer_fenetre():
        root.destroy()
    f1 = Frame(root, bd=1, relief="solid")
    f1.pack(pady=10, padx=10)
    canevas = Canvas(f1,width=200,height=200)
    photo = PhotoImage(file="pokemon.gif",master=root)

    
    canevas.create_image(0, 0, anchor=NW, image=photo)
    canevas.grid(column=0, row=0)
    
    
        
    # --- F2 : MODE DE JEU ---
    f2 = Frame(root, bd=2, relief="solid", padx=10, pady=10)
    f2.pack(pady=10, padx=10)

    label_mode_de_jeu = Label(f2, text="Mode de Jeu:", padx=10, pady=10, font=("Helvetica", 10, "bold"))
    label_mode_de_jeu.grid(row=0, column=0, sticky="w")
    
    label_mode_1 = Label(f2, text="Humain contre Humain", padx=5, pady=10)
    rd_btn_1 = Radiobutton(f2, variable=choix_mode, value=False)
    label_mode_1.grid(row=0, column=1, sticky="w")
    rd_btn_1.grid(row=0, column=2, sticky="w")

    label_mode_2 = Label(f2, text="Humain contre IA", padx=5, pady=10)
    rd_btn_2 = Radiobutton(f2, variable=choix_mode, value=True)
    label_mode_2.grid(row=0, column=3, sticky="w")
    rd_btn_2.grid(row=0, column=4, sticky="w")
    
    instruction = Label(f2, text="(L'IA joue toujours en tant que Joueur 2)", padx=30, pady=5)
    instruction.grid(row=1, column=0, columnspan=8, sticky="w")

    # --- F3 : QUI COMMENCE ---
    f3 = Frame(root, bd=3, relief="solid", padx=10, pady=10)
    f3.pack(pady=10, padx=10)

    label_qui_commence = Label(f3, text="Qui commence en premier:", padx=10, pady=10, font=("Helvetica", 10, "bold"))
    label_qui_commence.grid(row=0, column=0, sticky="w")
    label_joueur_1 = Label(f3, text="Joueur 1", padx=5, pady=10)
    rd_btn_j1 = Radiobutton(f3, variable=choix_premier_joueur, value=0)
    label_joueur_1.grid(row=0, column=1, sticky="w")
    rd_btn_j1.grid(row=0, column=2, sticky="w")

    label_joueur_2 = Label(f3, text="Joueur 2", padx=5, pady=10)
    rd_btn_j2 = Radiobutton(f3, variable=choix_premier_joueur, value=1)
    label_joueur_2.grid(row=0, column=3, sticky="w")
    rd_btn_j2.grid(row=0, column=4, sticky="w")

    # --- F4 : NOMS DES JOUEURS ---
    f4 = Frame(root, bd=4, relief="solid", padx=10, pady=10)
    f4.pack(pady=10, padx=10)
    Label(f4, text="Nom Joueur 1 :", padx=5, pady=5).grid(row=1, column=0, sticky="w")
    
    entry_j1 = Entry(f4, textvariable=nom_joueur_1, width=25)
    entry_j1.grid(row=1, column=1, sticky="w")
    
    Label(f4, text="Nom Joueur 2 :", padx=5, pady=5).grid(row=2, column=0, sticky="w")
    
    entry_j2 = Entry(f4, textvariable=nom_joueur_2, width=25)
    entry_j2.grid(row=2, column=1, sticky="w")

    # --- F5 : BOUTON TERMINER (CORRECTIONS APPLIQUÉES) ---
    f5 = Frame(root, bd=5, relief="solid", padx=10, pady=10)
    
    # Correction 1 & 2 : Utilisation de la fonction terminer_et_recuperer SANS parenthèses,
    # et correction de la syntaxe des arguments (virgules manquantes/mal placées).
    bouton_terminer = Button(
        f5, 
        text="Terminer la configuration", 
        command=fermer_fenetre, # Appelle la fonction de récupération des données et de fermeture
        fg="green", 
        font=("Helvetica", 10, "bold")
    )
    
    # Correction 3 : Ligne d'erreur retirée.
    # Correction 4 : Affichage du bouton dans le Frame f5
    bouton_terminer.pack(side="left", padx=10)
    
    f5.pack(pady=20, padx=10)
    
    # Correction 5 : Suppression de la parenthèse fermante en trop
    root.wait_window(root)
    return [choix_mode.get(), choix_premier_joueur.get(), nom_joueur_1.get(), nom_joueur_2.get()]

    
