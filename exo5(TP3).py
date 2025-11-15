from save import save_game, load_game
import os

class Joueur:
    def _init_(self, nom, pv=100):
        self.nom = nom
        self.pv = pv
        self.inventaire = []
    
    def attaquer(self):
        print(f"{self.nom} attaque !")
        return 10
    
    def fouiller(self):
        item = "potion"
        self.inventaire.append(item)
        print(f"{self.nom} a trouvé une {item} !")
    
    def reposer(self):
        self.pv = min(100, self.pv + 20)
        print(f"{self.nom} se repose. PV: {self.pv}")
    
    def to_dict(self):
        return {
            'nom': self.nom,
            'pv': self.pv,
            'inventaire': self.inventaire
        }
    
    @classmethod
    def from_dict(cls, data):
        joueur = cls(data['nom'], data['pv'])
        joueur.inventaire = data['inventaire']
        return joueur

def jouer():
    # Essayer de charger une sauvegarde
    if os.path.exists("sauvegarde.json"):
        try:
            reponse = input("Sauvegarde trouvée. Charger ? (o/n): ")
            if reponse.lower() == 'o':
                data = load_game("sauvegarde.json")
                joueur = Joueur.from_dict(data)
                print(f"Partie chargée - {joueur.nom}: PV={joueur.pv}, Inventaire={joueur.inventaire}")
            else:
                nom = input("Entrez votre nom: ")
                joueur = Joueur(nom)
        except Exception as e:
            print(f"Erreur lors du chargement: {e}")
            nom = input("Entrez votre nom: ")
            joueur = Joueur(nom)
    else:
        nom = input("Entrez votre nom: ")
        joueur = Joueur(nom)
    
    # Boucle de jeu
    while joueur.pv > 0:
        print(f"\n--- {joueur.nom} ---")
        print(f"PV: {joueur.pv}")
        print(f"Inventaire: {joueur.inventaire}")
        print("Actions: 1-Attaquer, 2-Fouiller, 3-Se reposer, 4-Sauvegarder et quitter")
        
        try:
            choix = input("Votre choix: ")
            
            if choix == "1":
                joueur.attaquer()
            elif choix == "2":
                joueur.fouiller()
            elif choix == "3":
                joueur.reposer()
            elif choix == "4":
                save_game(joueur.to_dict(), "sauvegarde.json")
                print("Partie sauvegardée !")
                break
            else:
                print("Choix invalide")
        
        except KeyboardInterrupt:
            print("\n\nPartie interrompue. Voulez-vous sauvegarder ?")
            sauvegarder = input("Sauvegarder avant de quitter ? (o/n): ")
            if sauvegarder.lower() == 'o':
                save_game(joueur.to_dict(), "sauvegarde.json")
                print("Partie sauvegardée !")
            break
        except Exception as e:
            print(f"Erreur: {e}")
    
    if joueur.pv <= 0:
        print("Game Over!")

jouer()