import pandas as pd
import random as rd

class Pokemon:
    # Utilisation de l'alias standard 'pd'
    d = pd.read_csv('pokemon.csv')
    df=d
    
    def __init__(self, name=None, Type1=None, Type2=None, HP=1, Attack=1, Defense=1, 
                 SP_Attack=1, SP_Defense=1, Speed=1, Level=1, Legendary=False,Total=1):
        # 2. Uniformisation des PV à self.HP
        self.name = name
        self.Type1 = Type1
        self.Type2 = Type2
        self.HP = HP # PV Max
        self.current_HP = HP # PV Actuels
        self.Attack = Attack
        self.Defense = Defense
        self.SP_Attack = SP_Attack
        self.SP_Defense = SP_Defense
        self.Speed = Speed
        self.Level = Level
        self.Legendary = Legendary
        self.Total = Total # Ajout de Total pour les métadonnées

    def creer_pokemon(self):
        # Tirage au sort d'un indice basé sur le nombre de lignes actuel
        indice = rd.randint(0, Pokemon.df.shape[0] - 1)
        info_pokemon = Pokemon.df.iloc[indice]
        # Supprime la ligne de l'indice tiré au sort (axis=0 pour ligne)
        Pokemon.df = Pokemon.df.drop(indice, axis=0)
        Pokemon.df = Pokemon.df.reset_index(drop=True)
        
        # Attribution des attributs de l'instance
        self.name = info_pokemon['Name']
        self.HP = info_pokemon['HP'] # PV Max
        self.current_HP = info_pokemon['HP'] # PV Actuels initialisés aux PV Max
        self.Type1 = info_pokemon['Type 1']
        self.Type2 = info_pokemon['Type 2']
        self.Total= info_pokemon['Total']
        self.Attack = info_pokemon['Attack']
        self.Defense = info_pokemon['Defense']
        self.SP_Attack = info_pokemon['Sp. Atk']
        self.SP_Defense = info_pokemon['Sp. Def']
        self.Speed = info_pokemon['Speed']
        self.Legendary = info_pokemon['Legendary']
        self.Total = info_pokemon['Total']

    def damage(self, other, is_special_attack):
        Niv = self.Level
        BASE_POWER = self.Total
        
        if is_special_attack: # True pour attaque spéciale
            Att= self.SP_Attack
            Def= other.SP_Defense
        else: # False pour attaque physique
            Att = self.Attack
            Def = other.Defense
            
        # Facteur aléatoire entre 0.85 et 1.00
        random_factor = rd.randint(85, 100) / 100.0
        
        # Formule de dégâts (ajustée et simplifiée)
        # Damage = ((((2 * Niv / 5) + 2) * BASE_POWER * Att / Def) / 50) + 2
        damage_pre_random = ((((2 * Niv / 5) + 2) * Att * BASE_POWER)) / Def
        damage = int((damage_pre_random / 50 ) * random_factor)
        return [damage,other.current_HP-damage==0,other.current_HP-damage<=0]
    def attack(self,other,is_special_attack):
        L_1=self.damage(other,is_special_attack)
        L_2=other.damage(self,is_special_attack)
        damage_1=L_1[0]
        damage_2=L_2[0]
        match_nul=L_1[1] and L_2[1]
        victoire=L_1[2] and not L_2[2]
        defaite=L_2[2] and not L_1[2]
        if victoire or defaite:#un est mort
            self.Level+=1
            other.Level+=1
            if victoire:
                self.current_HP-=damage_2   
                other.current_HP=other.HP
                return 1 #perte du défenseur
            else:
                self.current_HP=self.HP
                other.current_HP-=damage_1
                return -1
        elif match_nul:
            return 0
        else:#aucun des deux n'est mort
            self.current_HP-=damage_2
            other.current_HP-=damage_1
            return 2

        
    def str(self):
        return f"{self.name},{self.Total},{self.current_HP},{self.Attack},{self.Defense},{self.SP_Attack},{self.SP_Defense},{self.Speed},{self.Level},{self.Legendary}"





