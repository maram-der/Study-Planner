# StudyPlanner

Application web d'organisation du temps d'étude : l'étudiant enregistre ses matières, découpe chaque matière en chapitres et en étapes, planifie ses séances de la semaine et suit son avancement.

Mini-projet du module **Outils de travail collaboratif (Génie logiciel)** — L2 Informatique (L2-CS), Institut Supérieur d'Informatique (ISI), Université de Tunis El Manar, 2026/2027.

- **Réalisé par :** Maram Derbala et Hani Chabir
- **Encadrante :** Dr. Zakia Zouaghia

## Fonctionnalités

| Module | Exigences | État |
|---|---|---|
| Compte : inscription, connexion, déconnexion | RF1–RF3 | ✅ réalisé |
| Matières : ajout, modification, suppression, heures par semaine | RF5–RF7 | ✅ réalisé |
| Planning : séances par jour avec méthode d'étude et note | RF8–RF10 | ✅ réalisé |
| Chapitres et étapes, pourcentage d'avancement | RF11 | ✅ réalisé |
| Tableau de bord (accueil) : séances du jour, charge de la semaine, avancement par matière | RF24, RF26–RF27 | 🟡 en partie |
| Modifier son profil | RF4 | ⏳ à venir |
| Maîtrise et historique | RF12–RF13 | ⏳ à venir (table déjà créée) |
| Échéances et alertes | RF14–RF18 | ⏳ à venir (table déjà créée) |
| Chronomètre d'étude, heures prévues / réelles | RF19–RF23, RF25 | ⏳ à venir (table déjà créée) |

## Technologies

- **Python 3.10+** et **Flask 3** (serveur web, routes)
- **Flask-Login** (sessions et pages protégées)
- **Flask-SQLAlchemy** + **SQLite** (base de données, sans requête SQL écrite à la main)
- **Jinja2** + **Bootstrap 5** (pages HTML, affichage adapté au téléphone)
- **email-validator** (vérification du format des e-mails)

## Installation et lancement

**Prérequis :** [Python 3.10 ou plus récent](https://www.python.org/downloads/). Sous Windows, cocher « Add python.exe to PATH » pendant l'installation.

**Récupérer le projet :** sur GitHub, bouton **Code → Download ZIP**, puis extraire le dossier. Avec Git : `git clone https://github.com/maram-der/Study-Planner.git`.

### Windows : un double-clic

Double-cliquer sur **`lancer.bat`**, dans le dossier du projet.

- Le premier lancement installe tout ce qu'il faut (1 à 2 minutes, connexion Internet nécessaire).
- Le navigateur s'ouvre ensuite sur <http://127.0.0.1:5000>.
- Pour arrêter l'application, fermer la fenêtre noire.

### Windows, Linux ou macOS : deux commandes

Dans un terminal ouvert dans le dossier du projet :

```bash
pip install -r requirements.txt
python app.py
```

Puis ouvrir <http://127.0.0.1:5000>. Pour arrêter : `Ctrl + C` dans le terminal.

Sous Linux et macOS, écrire `pip3` et `python3` si `pip` et `python` ne sont pas reconnus.

### Première utilisation

Créer un compte avec **Inscription**, puis se connecter. La base de données (`instance/studyplanner.db`) est créée toute seule au premier lancement.

### En cas de problème

| Problème | Solution |
|---|---|
| `python` ou `pip` n'est pas reconnu (Windows) | Remplacer par `py` et `py -m pip`, ou réinstaller Python en cochant « Add python.exe to PATH ». |
| Le port 5000 est déjà pris (sur macOS, il l'est souvent par AirPlay) | Lancer `flask --app app run --port 5050` et ouvrir <http://127.0.0.1:5050>. |
| « Email ou mot de passe incorrect » avec un compte qui existe | Une autre copie de l'application tourne déjà, avec sa propre base. Fermer toutes les fenêtres où StudyPlanner tourne, puis relancer. |
| Repartir d'une base vide | Arrêter l'application, puis supprimer `instance/studyplanner.db`. |

<details>
<summary>Installation avec un environnement virtuel (facultatif, pour ne pas mélanger les dépendances avec celles d'autres projets)</summary>

`lancer.bat` le fait déjà tout seul. À la main :

```bash
python -m venv venv
venv\Scripts\python -m pip install -r requirements.txt    # Windows
venv\Scripts\python app.py                                # Windows
venv/bin/python -m pip install -r requirements.txt        # Linux / macOS
venv/bin/python app.py                                    # Linux / macOS
```

Il n'y a pas besoin d'« activer » l'environnement : on appelle directement le Python qu'il contient.

</details>

### Configuration

| Variable d'environnement | Rôle | Par défaut |
|---|---|---|
| `SECRET_KEY` | Signe le cookie de session. **À définir avec une valeur secrète en ligne.** | une clé de développement local |

## Structure du projet

```text
Study-Planner/
├── app.py               # point d'entrée : configuration, Flask-Login, tableau de bord (accueil)
├── models.py            # les 8 classes SQLAlchemy (tables de la base)
├── routes/
│   ├── auth.py          # inscription, connexion, déconnexion
│   └── matieres.py      # matières, chapitres, étapes, planning
├── templates/           # pages HTML (Jinja2)
│   ├── base.html        # gabarit commun : barre de navigation, messages, Bootstrap
│   ├── accueil.html     # tableau de bord
│   ├── connexion.html, inscription.html
│   ├── matieres.html, ajouter_matiere.html, modifier_matiere.html
│   ├── chapitres.html   # chapitres, étapes et avancement d'une matière
│   └── planning.html    # séances planifiées d'une matière
├── static/css/style.css # couleurs et styles propres à l'application
├── lancer.bat           # installation et lancement en un double-clic (Windows)
└── requirements.txt     # dépendances Python
```

L'application suit l'architecture **MVC** : `models.py` (modèle), `routes/` et `app.py` (contrôleurs), `templates/` (vues).

## Modèle de données

```text
Utilisateur 1 ── 0..* Matiere 1 ── 0..* Chapitre 1 ── 0..* Etape
                        Matiere 1 ── 0..* SeancePrevue
                        Matiere 1 ── 0..* SeanceEtude, Echeance, HistoriqueMaitrise  (prochains incréments)
```

Supprimer une matière supprime aussi tout ce qui lui appartient (suppression en cascade).

## Sécurité

- Mots de passe stockés **hachés** (Werkzeug), jamais en clair.
- Toutes les pages, sauf l'inscription et la connexion, exigent d'être connecté.
- Un étudiant ne peut ni voir ni modifier les matières d'un autre : la réponse est 404.
- Requêtes via l'ORM SQLAlchemy : une tentative d'injection SQL est enregistrée comme du simple texte.

## Tests

Les tests sont des scénarios **boîte noire** : un script envoie de vraies requêtes HTTP à l'application lancée sur une base vide. Ils couvrent le fonctionnel (comptes, matières, chapitres, étapes, planning), la validation des saisies et la sécurité. Le script `scenarios_tests.py` et ses résultats sont fournis dans le dossier `Livrables/Tests` du rendu, et décrits dans le rapport.

Pour les relancer :

1. lancer l'application sur une base vide, sur le port 5055 : `flask --app app run --port 5055` ;
2. dans un autre terminal, depuis le dossier du script : `python scenarios_tests.py <chemin>/Study-Planner/instance/studyplanner.db` (le script lit la base pour vérifier que le mot de passe est haché).

## Méthodologie

Le projet suit un **modèle incrémental** : les besoins sont fixés par le cahier des charges (27 exigences), et chaque incrément ajoute une fonctionnalité complète, testée et versionnée sur GitHub (socle et modèles, puis comptes et matières, planning, chapitres et design, tableau de bord).
