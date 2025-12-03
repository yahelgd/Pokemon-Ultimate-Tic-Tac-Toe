from configuration import configuration_jeu
from jeu import Jeu
from tkinter import *
from graphique import *
config = configuration_jeu()
jeu=Jeu(config[2],config[3],config[0])
root = Tk()
tour=config[1]
morpion= MorpionUltimeSimple(root,jeu,tour)
root.mainloop()


        