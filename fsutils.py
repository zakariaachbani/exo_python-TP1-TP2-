import os

def list_txt_files(folder):
    return [f for f in os.listdir(folder) if f.endswith(".txt")]

def read_files(files):
    texts = []
    for f in files:
        with open(f, "r", encoding="utf-8") as file:
            texts.append(file.read())
    return texts

def write_glossary(filename, glossary):
    with open(filename, "w", encoding="utf-8") as f:
        for word, count in sorted(glossary.items()):
            f.write(f"{word} {count}\n")
