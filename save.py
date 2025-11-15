import json

def save_game(data, path):
    #Sauvegarde les données du jeu
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

def load_game(path):
    #Charge les données du jeu
    with open(path, 'r') as f:
        return json.load(f)