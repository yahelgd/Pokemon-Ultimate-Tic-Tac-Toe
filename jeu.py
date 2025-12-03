from pokemon import Pokemon 
from joueur import Joueur 
from tkinter import *
class Jeu:
    nombre_pokemon=60
    def __init__(self,Joueur_1,Joueur_2,mode_Jeu):
        self.joueur1=Joueur(Joueur_1,not mode_Jeu)
        self.joueur2=Joueur(Joueur_2,mode_Jeu)
        self.nombre_pokemon=Jeu.nombre_pokemon
        self.mode_Jeu=mode_Jeu
        for i in range(Jeu.nombre_pokemon):
            pkmn1=Pokemon()
            pkmn1.creer_pokemon()
            self.joueur1.ajouter_pokemon(pkmn1)
            pkmn2=Pokemon()
            pkmn2.creer_pokemon()
            self.joueur2.ajouter_pokemon(pkmn2)

        
        # Ajouter d'autres éléments d'interface utilisateur ici