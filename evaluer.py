import csv
import json

import mlflow

MODELE = "llama3.1:8b"
VERSION_PROMPT = "v8"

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
    if "nb_actions" in attendu:
        total += 1
        if int(ligne["nb_actions"]) == attendu["nb_actions"]:
            reussis += 1
        else:
            print(f"ECHEC {fichier} : {ligne['nb_actions']} actions au lieu de {attendu['nb_actions']}")

    # Test 2 : chaque action attendue est présente
    if "mots_actions" in attendu:
        for mot in attendu["mots_actions"]:
            total += 1
            if mot in ligne["actions"].lower():
                reussis += 1
            else:
                print(f"ECHEC {fichier} : aucune action ne parle de « {mot} »")

    # Test 3 : l'urgence est acceptable
    if "urgences_acceptees" in attendu:
        total += 1
        if ligne["urgence"] in attendu["urgences_acceptees"]:
            reussis += 1
        else:
            print(f"ECHEC {fichier} : urgence « {ligne['urgence']} » non acceptée")
    # Test 4 : le risque de fraude est le bon
    if "fraudes_acceptees" in attendu:
        total += 1
        if ligne["risque_fraude"] in attendu["fraudes_acceptees"]:
            reussis += 1
        else:
            print(f"ECHEC {fichier} : fraude « {ligne['risque_fraude']} » au lieu de {attendu['fraudes_acceptees']}")

print(f"\nScore : {reussis}/{total}")

# --- Enregistrement de l'essai dans MLflow ---
durees = [float(ligne["duree_s"]) for ligne in lignes.values()]
duree_moyenne = sum(durees) / len(durees)

mlflow.set_experiment("resume-emails")
with mlflow.start_run(run_name=f"{MODELE} - {VERSION_PROMPT}"):
    mlflow.log_artifact("traitement.py")
    mlflow.log_param("modele", MODELE)
    mlflow.log_param("version_prompt", VERSION_PROMPT)
    mlflow.log_metric("score", reussis)
    mlflow.log_metric("score_pourcent", round(100 * reussis / total, 1))
    mlflow.log_metric("duree_moyenne_s", round(duree_moyenne, 1))
    mlflow.log_artifact("resumes.csv")
    mlflow.log_artifact("tests.json")

print("Résultat enregistré dans MLflow")