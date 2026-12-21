# Résumé d'e-mails par IA (LLM local)

Outil Python qui résume des e-mails professionnels et en extrait les actions à faire, avec leur échéance et un niveau d'urgence. Le modèle tourne en local avec **Ollama** : aucune donnée ne sort de la machine.

## Fonctionnement

1. Lit tous les e-mails du dossier `emails/`.
2. Envoie chaque e-mail à un LLM avec un prompt structuré, et récupère une réponse en JSON.
3. Nettoie et valide la réponse (clés présentes, format correct), avec jusqu'à 3 essais.
4. Signale les tentatives d'injection de prompt.
5. Exporte tous les résultats dans `resumes.csv`.

## Évaluation

Un jeu de tests de 10 e-mails (`tests.json` + `evaluer.py`) couvre des cas difficiles : e-mail sans action, newsletter, e-mail en anglais, date floue, e-mail long, et deux tentatives d'injection de prompt.

| Modèle | Score | Temps moyen par e-mail |
| --- | --- | --- |
| llama3.2 (3B) | 27/32 | environ 14 s |
| llama3.1 (8B) | **32/32** | environ 34 s |

Choix retenu : **llama3.1:8b**, plus lent mais fiable sur tous les cas, adapté à un traitement par lot.

## Ce que j'ai appris

- Une modification du prompt peut améliorer un cas et en casser un autre : un jeu de tests est indispensable.
- Un JSON bien formé n'est pas forcément juste : il faut valider le format **et** vérifier le contenu.
- Le prompt compte autant que le modèle.
- Un petit modèle résiste mal à l'injection de prompt.

Le détail de chaque expérience est dans `journal.txt`.

## Installation

```
pip install ollama
ollama pull llama3.1:8b
python traitement.py
python evaluer.py
```

## Version automatisée avec n8n

Le dossier `n8n/` contient un workflow qui applique le même prompt aux vrais e-mails d'une boîte Gmail, et envoie les résultats dans une base Notion.

**Gmail (IMAP) → Anti-doublons → Filtre newsletters → llama3.1:8b → Nettoyage → Notion**

- **Anti-doublons** : chaque e-mail n'est traité qu'une fois, grâce à son `message-id`.
- **Filtre newsletters** : les e-mails avec l'en-tête `list-unsubscribe` sont écartés avant le modèle. Plus fiable, plus rapide, et sans appel inutile au LLM.
- **Nettoyage (JavaScript)** : extrait le JSON du modèle, normalise l'urgence et les dates, et ne plante jamais sur une réponse mal formée.
- **Lecture seule** : le workflow ne modifie jamais la boîte mail.

Leçons tirées des vrais e-mails :

- les boutons marketing (« découvrir », « postuler ») étaient pris pour des actions → filtre par règle ;
- le modèle ne connaît pas la date du jour → la date de réception est ajoutée au prompt ;
- le modèle ajoutait parfois une phrase autour du JSON → format JSON forcé + extraction dans le code.

Pour l'importer : dans n8n, **Import from file**, puis configurer ses propres connexions (Gmail, Ollama, Notion).

## Prochaines étapes

- Suivre les versions du prompt et du modèle avec **MLflow**.
- Ajouter un champ **« risque de fraude »** (demandes de paiement urgentes, liens suspects).
- Adapter le jeu de tests au workflow n8n.
- Héberger le workflow dans le cloud pour qu'il tourne en continu.
