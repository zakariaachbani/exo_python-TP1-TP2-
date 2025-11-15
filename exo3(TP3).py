import re
import unicodedata
from collections import Counter
from fsutils import list_txt_files, read_files, write_glossary

def normalize_word(word):
    #Met en minuscule et retire les accents
    word = word.lower()
    word = ''.join(
        c for c in unicodedata.normalize('NFD', word)
        if unicodedata.category(c) != 'Mn'
    )
    # retirer tout ce qui n'est pas lettre ou chiffre
    word = re.sub(r'[^a-z0-9]', '', word)
    return word

def extract_words(texts):
    #Retourne un compteur de mots uniques normalisés
    counter = Counter()
    for text in texts:
        for raw_word in text.split():
            word = normalize_word(raw_word)
            if word:
                counter[word] += 1
    return counter


folder = "./"  # ou ton dossier spécifique
txt_files = list_txt_files(folder)
texts = read_files(txt_files)
glossary_counter = extract_words(texts)
write_glossary("glossary.txt", glossary_counter)
print(f"Glossaire généré avec {len(glossary_counter)} mots.")
