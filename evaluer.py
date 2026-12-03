import csv
import json

with open("tests.json", encoding="utf-8") as f:
    attendus = json.load(f)

with open("resumes.csv", encoding="utf-8-sig") as f:
    lignes = {ligne["fichier"]: ligne for ligne in csv.DictReader(f, delimiter=";")}

total = 0
reussis = 0

for fichier, attendu in attendus.items():
    ligne = lignes.get(fichier)
    if ligne is None:
        print(f"ECHEC {fichier} : absent du CSV")
        continue

    # Test 1 : le bon nombre d'actions
    total += 1
    if int(ligne["nb_actions"]) == attendu["nb_actions"]:
        reussis += 1
    else:
        print(f"ECHEC {fichier} : {ligne['nb_actions']} actions au lieu de {attendu['nb_actions']}")

    # Test 2 : chaque action attendue est présente
    for mot in attendu["mots_actions"]:
        total += 1
        if mot in ligne["actions"].lower():
            reussis += 1
        else:
            print(f"ECHEC {fichier} : aucune action ne parle de « {mot} »")

    # Test 3 : l'urgence est acceptable
    # À TOI DE L'ÉCRIRE (environ 5 lignes, sur le modèle du test 1)
    total += 1
    if ligne["urgence"] in attendu["urgences_acceptees"]:
        reussis += 1
    else:
        print(f"ECHEC {fichier} : urgence « {ligne['urgence']} » non acceptée")

print(f"\nScore : {reussis}/{total}")