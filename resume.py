import json
import ollama

texte = open("email.txt", encoding="utf-8").read()

reponse = ollama.chat(
    model="llama3.2",
        messages=[
        {"role": "system", "content": "Tu es un assistant qui résume des e-mails professionnels. Tu réponds uniquement en JSON valide, sans aucun texte autour."},
        {"role": "user", "content": """Analyse l'e-mail ci-dessous et réponds avec exactement ce format JSON :

{
  "sujet": "une phrase courte",
  "resume": "un seul texte de 2 phrases maximum",
  "actions": [
    {"action": "ce qu'il faut faire", "echeance": "la date ou null"}
  ],
  "urgence": "basse" ou "moyenne" ou "haute"
}

Règles :
- Relève TOUTES les demandes de l'e-mail, y compris les rendez-vous et les points d'avancement.
- Chaque action a sa propre échéance.
- "resume" est une chaîne de caractères, pas une liste.
- "urgence" est écrit en minuscules.

E-mail :
""" + texte},
    ],
    format="json",
    options={"temperature": 0},
)

resultat = json.loads(reponse["message"]["content"])
print(json.dumps(resultat, indent=2, ensure_ascii=False))