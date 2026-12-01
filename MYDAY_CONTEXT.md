# MYDAY_CONTEXT

Document généré à partir du contenu réellement présent dans le projet `MyDay`.
Les informations absentes du code sont indiquées par **non trouvé**. La base
SQLite observée correspond à l'état présent au moment de l'analyse ; elle peut
changer indépendamment du code.

## 1. Présentation générale

### Identité et objectif

- Nom affiché : **MyDay**.
- Sous-titre : **Mon organisateur personnel**.
- Objectif : application web locale d'organisation personnelle, en français,
  combinant tâches, planning, objectifs, habitudes, journal quotidien et suivi
  sportif.
- Public visé : usage personnel. Aucun mécanisme de multi-utilisateur ou de
  séparation des données par utilisateur n'est implémenté dans `planner`.
- Utilisateur ou profil applicatif explicite : non trouvé. Le site affiche
  notamment la lettre `M` comme avatar statique.

### Fonctionnalités présentes

- **Tableau de bord** : tâches du jour, statistiques de tâches, habitudes
  actives, objectifs de la semaine, séances sportives terminées et prochaine
  séance planifiée.
- **Tâches** : création, modification, suppression, recherche texte, filtres
  par catégorie/priorité/statut, bascule rapide terminé/non terminé, statuts
  `À faire`, `En cours`, `Terminée`, priorité et répétition `Aucune`,
  `Quotidienne` ou `Hebdomadaire`.
- **Planning hebdomadaire** : affichage sur sept jours, navigation de semaine,
  ajout rapide, déplacement d'une tâche, tâches non planifiées et bilan chiffré.
- **Calendrier mensuel** : navigation mois précédent/suivant, sélection d'un
  jour, indicateurs de tâches et ajout d'une tâche à une date.
- **Objectifs** : catégories éducation/personnel/sport/santé, date cible,
  progression de 0 à 100, statuts actif/terminé/en pause et jalons
  ajoutables/validables.
- **Habitudes** : fréquences quotidienne, hebdomadaire ou personnalisée,
  validation par date, historique hebdomadaire, taux de complétion et série
  courante. Une habitude hebdomadaire peut être validée une fois dans la
  semaine ; l'habitude du cahier de prière est limitée au vendredi.
- **Journal quotidien** : humeur, activités, réussites, gratitude, difficultés
  et amélioration du lendemain, avec navigation par date.
- **Suivi sportif** :
  - profil physique : poids, taille, objectif de poids et jours d'entraînement ;
  - mesures de poids et calcul d'IMC ;
  - séances de musculation, cardio, jambes, haut du corps, abdominaux, yoga ou
    autre ;
  - bibliothèque d'exercices ;
  - exercices attachés aux séances, séries, répétitions, charge et durée ;
  - historique, détail, validation/suppression de séances et progression par
    exercice.
- **Sauvegarde** : export JSON téléchargeable et import JSON en mode fusion ou
  remplacement, avec case de confirmation.
- **Catégories** : ajout d'une catégorie et de sa couleur depuis Paramètres.
- **Administration Django** : les modèles de l'application sont enregistrés
  dans `/admin/`.

## 2. Stack technique

### Langages et bibliothèques

- Python : version de l'environnement local observé **3.12.10**.
- Framework : **Django 6.1.3**, déclaré dans
  [`requirements.txt`](C:/Users/DELL/Desktop/personnel/MyDay/requirements.txt).
- Base de données : SQLite via `django.db.backends.sqlite3`.
- Templates : Django Templates.
- Front-end : HTML et CSS statiques ; JavaScript natif minimal.
- Bibliothèque UI externe : non trouvée. Le style est écrit dans
  [`static/planner/app.css`](C:/Users/DELL/Desktop/personnel/MyDay/static/planner/app.css).
- Dépendances applicatives supplémentaires : non trouvées dans
  `requirements.txt`.

### Commandes et outils

Le fichier [`manage.py`](C:/Users/DELL/Desktop/personnel/MyDay/manage.py) utilise
`DJANGO_SETTINGS_MODULE=config.settings`.

Commandes Django standard disponibles :

```text
.venv\Scripts\python.exe manage.py runserver
.venv\Scripts\python.exe manage.py check
.venv\Scripts\python.exe manage.py test planner
.venv\Scripts\python.exe manage.py migrate
```

Le lancement utilisateur est prévu par
[`Lancer_MyDay.bat`](C:/Users/DELL/Desktop/personnel/MyDay/Lancer_MyDay.bat) :

```bat
@echo off
title MyDay - Mon organiseur personnel
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Erreur : environnement virtuel introuvable.
    pause
    exit /b
)
call .venv\Scripts\activate.bat
echo Demarrage de MyDay...
start "" cmd /c "timeout /t 3 /nobreak >nul & start http://127.0.0.1:8000/"
python manage.py runserver 127.0.0.1:8000
pause
```

Validation exécutée pendant l'analyse :

- `manage.py check` : succès, aucun problème signalé.
- `manage.py test planner` : succès, **21 tests** passés.

Gestionnaire de paquets explicite : non trouvé. L'environnement `.venv` est
présent dans le projet mais son contenu n'est pas une configuration de
déploiement.

### Hébergement et déploiement

- Développement local : `127.0.0.1:8000`.
- WSGI : [`config/wsgi.py`](C:/Users/DELL/Desktop/personnel/MyDay/config/wsgi.py).
- ASGI : [`config/asgi.py`](C:/Users/DELL/Desktop/personnel/MyDay/config/asgi.py).
- Configuration cloud, Docker, CI/CD ou serveur de production : non trouvée.

## 3. Architecture et structure du projet

### Arborescence utile

```text
MyDay/
├── manage.py                         # Entrée des commandes Django
├── Lancer_MyDay.bat                  # Lanceur Windows local
├── requirements.txt                  # Dépendance Django
├── db.sqlite3                        # Base SQLite active
├── config/
│   ├── settings.py                   # Configuration Django
│   ├── urls.py                       # Admin, routes planner, erreurs 404/500
│   ├── asgi.py                       # Point d'entrée ASGI
│   └── wsgi.py                       # Point d'entrée WSGI
├── planner/
│   ├── models.py                     # Modèles métier
│   ├── forms.py                      # ModelForms et formset sportif
│   ├── views.py                      # Vues fonctionnelles et logique métier
│   ├── urls.py                       # Routage applicatif
│   ├── admin.py                      # Enregistrement admin
│   ├── tests.py                      # Tests Django
│   ├── migrations/                   # 14 migrations, schéma et données initiales
│   └── templatetags/planner_extras.py# Filtres français et catégories
├── templates/
│   ├── 404.html, 500.html             # Pages d'erreur
│   └── planner/                       # Templates des écrans
└── static/planner/
    ├── app.css                        # Styles et responsive
    ├── app.js                         # Confirmations JavaScript
    ├── images/                        # Illustrations JPG
    └── illustrations/                 # Illustrations SVG
```

Le dossier `.venv/` contient l'environnement local et n'est pas une partie
fonctionnelle de l'application.

### Points d'entrée et routing

- `config.urls` monte `planner.urls` à la racine et Django Admin sous `/admin/`.
- Le tableau de bord est `/`.
- Les routes détaillées sont dans
  [`planner/urls.py`](C:/Users/DELL/Desktop/personnel/MyDay/planner/urls.py) :
  `/tasks/`, `/week/`, `/calendar/`, `/goals/`, `/habits/`, `/journal/`,
  `/settings/` et `/sport/`, avec leurs routes CRUD et actions POST.
- Les vues sont des fonctions dans
  [`planner/views.py`](C:/Users/DELL/Desktop/personnel/MyDay/planner/views.py).
- `base.html` fournit la barre latérale, l'en-tête, les messages Django, le
  lien CSS et le JavaScript commun.

### Gestion de l'état et flux

- Pas de store front-end : l'état est en base SQLite et reconstruit par chaque
  vue.
- Les formulaires HTML POST sont validés par les `ModelForm` Django puis
  enregistrés dans la base.
- Les actions de bascule/suppression utilisent des vues POST, avec protection
  CSRF dans les templates.
- Les filtres de recherche, dates, mois et semaines utilisent les paramètres
  GET.
- Le JavaScript de [`static/planner/app.js`](C:/Users/DELL/Desktop/personnel/MyDay/static/planner/app.js)
  ne fait que demander une confirmation pour les éléments `data-confirm`.

## 4. Données et stockage

### Stockage

- Données métier : [`db.sqlite3`](C:/Users/DELL/Desktop/personnel/MyDay/db.sqlite3).
- Sessions Django et tables d'authentification : également dans SQLite, car
  `django.contrib.sessions`, `django.contrib.auth` et les applications Django
  associées sont activées.
- Fichiers statiques : répertoire `static/`.
- Données navigateur (`localStorage`, `sessionStorage`) : non trouvées.
- API distante : non trouvée.
- Les sauvegardes sont des fichiers JSON produits à la demande ; aucun
  répertoire de sauvegarde serveur n'est utilisé.

### Entités et relations

Les champs ci-dessous reprennent les modèles de
[`planner/models.py`](C:/Users/DELL/Desktop/personnel/MyDay/planner/models.py).
Les clés primaires Django `id` sont implicites lorsqu'elles ne sont pas listées.

| Entité | Champs principaux | Relations et contraintes |
|---|---|---|
| `Category` | `name` chaîne 80 unique, `color` chaîne 7 | Une catégorie possède plusieurs tâches ; suppression d'une catégorie met `Task.category` à null. |
| `Goal` | `title` 160, `description`, `category` (`educational`, `personal`, `sport`, `health`), `target_date`, `status` (`active`, `completed`, `paused`), `progress` 0-100, `created_at` | Possède des jalons ; les tâches peuvent référencer l'objectif, avec nullification à la suppression. |
| `GoalMilestone` | `goal`, `title` 160, `completed`, `position` | FK obligatoire vers `Goal`, suppression en cascade. |
| `Task` | `title` 180, `description`, `category`, `priority` (`low`, `normal`, `high`), `status` (`todo`, `doing`, `done`), `repetition` (`none`, `daily`, `weekly`), `notes`, `planned_date`, `due_date`, `goal`, `created_at` | FK optionnelles vers catégorie et objectif ; tri par statut, priorité, date planifiée et création. |
| `Habit` | `name` 120, `description`, `frequency` (`daily`, `weekly`, `custom`), `custom_days`, `active`, `created_at` | Possède des `HabitCompletion`; `custom_days` est une liste textuelle de jours. |
| `HabitCompletion` | `habit`, `date` | Contrainte unique `(habit, date)` ; cascade avec l'habitude. |
| `DailyJournal` | `mood`, `date` unique, `activities`, `achievements`, `gratitude`, `difficulties`, `tomorrow`, `updated_at` | Une entrée par date. |
| `PhysicalProfile` | `weight_kg`, `height_cm`, `target_weight_kg`, `weight_updated_at`, `training_days` | Profil global implicite : `_physical_profile()` utilise le premier profil ou crée un profil. |
| `WeightMeasurement` | `profile`, `weight_kg`, `measured_at` | FK vers profil, cascade ; tri par date. |
| `WorkoutSession` | `title`, `session_date`, `session_type`, `status`, `duration_minutes`, `notes`, `created_at` | Possède des `WorkoutExercise`; types et statuts à choix. |
| `Exercise` | `name` 120 unique, `exercise_type`, `muscle_group`, `duration_hint_minutes`, `description`, `personal_notes`, `created_at`, `updated_at` | Bibliothèque ; les entrées de séance gardent une FK nullable vers l'exercice. |
| `WorkoutExercise` | `session`, `library_exercise`, `name`, `exercise_type`, `sets`, `repetitions`, `duration_minutes`, `load_kg`, `notes`, `position` | FK séance en cascade ; bibliothèque en `SET_NULL`; possède des séries détaillées. |
| `WorkoutSet` | `exercise`, `set_number`, `repetitions`, `load_kg` | Contrainte unique `(exercise, set_number)`, cascade avec l'exercice. |

### Règles de modèle notables

- `Habit.can_complete_on()` interprète les jours en anglais ou français et
  renvoie si la date est autorisée.
- `Habit.completion_rate()` calcule le nombre de complétions sur le nombre
  total de jours de l'intervalle.
- `Habit.current_streak()` remonte les jours consécutifs terminés à partir de
  la date de fin.
- `PhysicalProfile.bmi()` calcule `poids / (taille_en_mètres²)`, arrondi à une
  décimale. `bmi_label()` classe les valeurs sous 18,5, sous 25, sous 30 ou
  au-delà.
- Le formulaire de séance limite `duration_minutes` à 0-1440.
- Les jours d'entraînement du profil doivent être des entiers séparés par des
  virgules, compris entre 0 et 6.

### État réel observé dans `db.sqlite3`

| Entité | Nombre de lignes |
|---|---:|
| `Category` | 9 |
| `Goal` | 1 |
| `GoalMilestone` | 0 |
| `Task` | 25 |
| `Habit` | 9 |
| `HabitCompletion` | 47 |
| `DailyJournal` | 2 |
| `PhysicalProfile` | 1 |
| `WeightMeasurement` | 2 |
| `WorkoutSession` | 1 |
| `Exercise` | 11 |
| `WorkoutExercise` | 11 |
| `WorkoutSet` | 0 |

Exemples réellement présents : catégories `Health & Sport`, `Housework`,
`Maison`, `Personal`, `Personnel`, `Santé`, `Sport`, `University`, `Études` ;
l'objectif `Une journée équilibrée : profiter, avancer et progresser` ; des
tâches liées aux études, au rangement et au stage ; neuf habitudes dont une
marche hebdomadaire, une habitude santé et un cahier de prière ; et les
exercices de bibliothèque semés par la migration `0014` (`Tapis`, `Hip
Thrust`, `Squat with Smith Machine`, `Leg Extension`, `Leg Curl`, `Hip
Abduction`, `Hip Adduction`, `Calf Raise`, `Stretching`, `Vélo – Cardio`).

### Export/import

`export_data()` exporte les modèles `Category`, `Goal`, `GoalMilestone`, `Task`,
`Habit`, `HabitCompletion`, `DailyJournal`, `Exercise`, `PhysicalProfile`,
`WeightMeasurement`, `WorkoutSession` et `WorkoutExercise` en JSON. Le modèle
`WorkoutSet` n'est pas exporté. L'import utilise des correspondances par nom ou
date, et le mode `replace` supprime seulement les données générales listées
dans la vue ; il ne supprime pas explicitement les séances, exercices de
séance, séries ou mesures avant réimport.

## 5. Interface utilisateur

### Écrans et composants

- [`dashboard.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/dashboard.html)
  : accueil, statistiques, tâches/habitudes du jour, objectifs et sport.
- [`tasks.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/tasks.html)
  : trois vues (aujourd'hui, à venir, retard), filtres et tableau complet.
- [`week.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/week.html)
  : grille sur sept jours, ajout rapide et synthèse.
- [`calendar.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/calendar.html)
  : calendrier mensuel, semaine sélectionnée et tâches du jour.
- [`goals.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/goals.html)
  : objectifs actifs/terminés, barres de progression et jalons.
- [`habits.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/habits.html)
  : navigation par jour, calendrier hebdomadaire et validation.
- [`journal.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/journal.html)
  : formulaire de réflexion et dates de journal.
- [`settings.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/settings.html)
  : export/import et catégories.
- [`sport.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/sport.html)
  : statistiques sportives, planning, profil, poids, performances et séances.
- [`sport_form.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/sport_form.html)
  : formulaire de séance avec formset d'exercices et données JSON de séries.
- [`exercise_library.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/exercise_library.html)
  : bibliothèque d'exercices.
- [`exercise_progress.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/exercise_progress.html)
  : filtrage et visualisation des performances.
- [`session_detail.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/session_detail.html)
  : détail d'une séance et séries.
- [`form.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/form.html)
  : enveloppe générique des formulaires.

### Navigation, thème et responsive

- Navigation fixe latérale de 250 px sur bureau.
- Palette pastel définie par variables CSS : crème, rose, beige, vert sauge,
  lavande et brun.
- Mise en page principalement CSS Grid/Flexbox.
- `@media(max-width:700px)` adapte la sidebar, les grilles, le calendrier et
  les formulaires ; `@media(max-width:900px)` adapte notamment la bibliothèque.
- La plupart des images ont un texte alternatif ; le sticker de base est
  explicitement décoratif (`alt=""`, `aria-hidden="true"`).
- Aucune bibliothèque de composants ou de graphiques n'est utilisée : les
  graphiques sont des colonnes HTML avec des hauteurs calculées côté serveur.

### Parcours principaux

1. **Ajouter une tâche** : bouton vers `/tasks/new/`, validation de `TaskForm`,
   enregistrement, message de succès puis redirection vers `/tasks/`.
2. **Consulter une journée** : ouvrir le tableau de bord pour les tâches du
   jour ou le calendrier, sélectionner une date puis ajouter/terminer une
   tâche.
3. **Planifier une semaine** : ouvrir `/week/`, choisir une semaine, ajouter une
   tâche dans une colonne ou déplacer une tâche existante.
4. **Suivre une habitude** : choisir une date passée ou présente, cliquer la
   validation ; une complétion existante est supprimée au second clic.
5. **Créer une séance** : ouvrir `/sport/sessions/new/`, saisir les données de
   séance, ajouter des exercices et éventuellement des séries, puis enregistrer.
6. **Sauvegarder** : télécharger `myday-backup.json`, puis réimporter avec
   confirmation et choix fusion/remplacement.

## 6. Logique métier importante

| Fonction | Fichier | Rôle |
|---|---|---|
| `dashboard` | `planner/views.py` | Agrège les tâches du jour, habitudes, objectifs de la semaine et statistiques sportives. |
| `task_list` | `planner/views.py` | Recherche, filtres et trois ensembles aujourd'hui/à venir/en retard. |
| `week` | `planner/views.py` | Normalise la date au lundi et calcule les totaux de la semaine. |
| `calendar_view` | `planner/views.py` | Construit les semaines visibles du mois et indexe les tâches par date. |
| `habits` | `planner/views.py` | Calcule taux, série, statut journalier et calendrier hebdomadaire. |
| `habit_complete` | `planner/views.py` | Bloque les dates futures, applique les jours personnalisés et bascule une complétion. |
| `journal` | `planner/views.py` | Garantit une entrée par date avec `get_or_create`. |
| `export_data` / `import_data` | `planner/views.py` | Sérialisation JSON, validation de structure et transaction d'import. |
| `_physical_profile` | `planner/views.py` | Fournit le profil unique implicite utilisé par le sport. |
| `sport` | `planner/views.py` | Construit planning sportif, IMC, mesures, statistiques et aperçus. |
| `_save_exercise_sets` | `planner/views.py` | Remplace les séries détaillées d'un exercice depuis le JSON du formulaire. |
| `exercise_progress` | `planner/views.py` | Filtre les exercices et calcule les hauteurs relatives charge/répétitions. |
| `Habit.can_complete_on`, `completion_rate`, `current_streak` | `planner/models.py` | Règles de disponibilité et statistiques d'habitude. |
| `PhysicalProfile.bmi`, `bmi_label` | `planner/models.py` | Calcul et interprétation de l'IMC. |
| `clean_training_days`, `clean_duration_minutes`, `clean_series_data` | `planner/forms.py` | Validations métier des formulaires. |
| `french_date`, `category_label`, `category_tone` | `planner/templatetags/planner_extras.py` | Présentation française et classes visuelles des catégories. |

Notifications et rappels automatiques : non trouvés. Les messages visibles
sont des messages Django après action utilisateur ; aucune tâche planifiée,
notification navigateur ou email effectif n'est implémenté.

## 7. Défauts et problèmes détectés

### Configuration et sécurité

- `DEBUG = True`, `ALLOWED_HOSTS = []` et une `SECRET_KEY` statique
  `django-insecure-...` sont présents dans `config/settings.py`; cette
  configuration est explicitement adaptée au développement et ne doit pas être
  déployée telle quelle.
- Le système Django Auth est installé, mais les routes de l'application ne
  demandent pas d'authentification et les modèles métier ne possèdent pas de
  FK vers `User` : toutes les données sont donc globales à l'instance.
- Le paramètre est nommé `MAILERS` alors que Django attend normalement
  `EMAIL_BACKEND`/`EMAIL_*`; aucun envoi d'e-mail n'est utilisé par les vues,
  donc la configuration mail effective est non trouvée.
- Aucun fichier de déploiement, rotation de secret, configuration HTTPS,
  limitation de taille de sauvegarde ou politique de sauvegarde automatique
  n'a été trouvé.

### Sauvegarde et intégrité des données

- `WorkoutSet` est absent de l'export et de l'import, alors que les séries sont
  une entité persistée : une sauvegarde ne préserve donc pas les séries.
- Le mode `replace` de `import_data()` efface certaines entités mais pas
  explicitement `WorkoutSession`, `WorkoutExercise`, `WorkoutSet`,
  `PhysicalProfile`, `WeightMeasurement` ni les données de bibliothèque ; le
  remplacement n'est donc pas un remplacement complet de la base métier.
- L'import fait des rapprochements par titre de tâche, nom d'objectif, nom
  d'habitude ou date de séance plutôt que par clé primaire ; deux éléments
  homonymes peuvent être fusionnés.
- Les erreurs d'import sont affichées par message Django, sans journalisation
  persistante ni rapport détaillé par ligne.

### Bugs ou incohérences visibles

- `journal()` autorise la navigation vers une date future et crée alors une
  ligne de journal vide via `get_or_create`, contrairement au suivi des
  habitudes qui bloque explicitement les dates futures.
- La vue `habit_complete()` affiche le message « uniquement le vendredi » pour
  toute habitude personnalisée non autorisée, même si la restriction réelle
  vient d'un autre jour configuré.
- Des catégories semées en anglais (`University`, `Personal`, `Housework`,
  `Health & Sport`) coexistent avec leurs équivalents français ; le filtre
  d'affichage traduit certaines valeurs mais ne fusionne pas les lignes en
  base.
- La bibliothèque d'exercices utilise une FK nullable vers `Exercise`, mais le
  nom et le type sont aussi copiés dans `WorkoutExercise`; une modification
  ultérieure d'un exercice de bibliothèque ne met pas à jour l'historique copié.

### Performance, accessibilité et maintenance

- Plusieurs vues chargent des listes puis calculent des propriétés en boucle ;
  `sport()` réutilise notamment un queryset de séances dans plusieurs
  expressions et le template appelle `session.exercises.count()` pour chaque
  séance, ce qui peut provoquer des requêtes supplémentaires.
- Les graphiques sont rendus avec des styles inline ; il n'y a pas de
  bibliothèque de graphique ni de données agrégées dédiées.
- L'icône de navigation et certains contrôles utilisent des caractères
  Unicode sans libellé visible ; plusieurs contrôles sont néanmoins munis
  d'`aria-label`.
- Les templates contiennent des textes adressés au féminin (« prête »,
  « reconnaissante ») sans préférence utilisateur configurable.
- Le fichier CSS contient plusieurs règles très condensées sur une seule
  ligne ; cela complique la maintenance.
- TODO/FIXME/HACK applicatifs : aucun trouvé hors du code tiers de `.venv`.
- Fonctionnalités annoncées dans l'interface mais non connectées : non trouvé
  au-delà des problèmes listés ci-dessus.

## 8. Fichiers clés

### 1. [`config/settings.py`](C:/Users/DELL/Desktop/personnel/MyDay/config/settings.py)

Configuration Django : applications installées, middleware, templates, SQLite,
locale `fr-fr`, fuseau `Europe/Paris`, fichiers statiques et mode debug.

Contenu complet :

```python
"""
Django settings for config project.

Generated by 'django-admin startproject' using Django 6.1.3.
"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = 'django-insecure-zj@0eq*qda0l)_ada0ol&wukiw_bg06%j(9g@ac$f^npr=(c!'
DEBUG = True
ALLOWED_HOSTS = []

INSTALLED_APPS = [
    'django.contrib.admin', 'django.contrib.auth', 'django.contrib.contenttypes',
    'django.contrib.sessions', 'django.contrib.messages',
    'django.contrib.staticfiles', 'planner',
]
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
ROOT_URLCONF = 'config.urls'
TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [BASE_DIR / 'templates'],
    'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages',
    ]},
}]
WSGI_APPLICATION = 'config.wsgi.application'
DATABASES = {'default': {
    'ENGINE': 'django.db.backends.sqlite3',
    'NAME': BASE_DIR / 'db.sqlite3',
}}
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Europe/Paris'
USE_I18N = True
USE_TZ = True
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
MAILERS = {'default': {
    'BACKEND': 'django.core.mail.backends.console.EmailBackend',
}}
```

### 2. [`config/urls.py`](C:/Users/DELL/Desktop/personnel/MyDay/config/urls.py)

Expose `/admin/`, inclut `planner.urls` à `/` et branche les gestionnaires
personnalisés `planner.views.error_404` et `error_500`.

Contenu complet :

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('planner.urls')),
]
handler404 = "planner.views.error_404"
handler500 = "planner.views.error_500"
```

### 3. [`requirements.txt`](C:/Users/DELL/Desktop/personnel/MyDay/requirements.txt)

```text
Django==6.1.3
```

### 4. [`manage.py`](C:/Users/DELL/Desktop/personnel/MyDay/manage.py)

Entrée standard Django ; configure `DJANGO_SETTINGS_MODULE` sur
`config.settings` puis délègue à `execute_from_command_line`.

### 5. [`planner/models.py`](C:/Users/DELL/Desktop/personnel/MyDay/planner/models.py)

Définit les 13 entités métier, leurs choix, contraintes, relations, méthodes
de calcul d'habitude et d'IMC, ainsi que l'ordre de tri.

### 6. [`planner/views.py`](C:/Users/DELL/Desktop/personnel/MyDay/planner/views.py)

Contient les 46 fonctions de vue et utilitaires : tableau de bord, CRUD
planning, objectifs, habitudes, journal, import/export et tout le module sport.

### 7. [`planner/forms.py`](C:/Users/DELL/Desktop/personnel/MyDay/planner/forms.py)

Contient les ModelForms, validations de jours/durée/séries et le
`WorkoutExerciseFormSet` inline pour les exercices d'une séance.

### 8. [`planner/urls.py`](C:/Users/DELL/Desktop/personnel/MyDay/planner/urls.py)

Déclare le routing nommé de tous les écrans et actions POST ; l'ensemble des
routes métier est sous le namespace `planner`.

### 9. [`planner/migrations/`](C:/Users/DELL/Desktop/personnel/MyDay/planner/migrations)

Les 14 migrations créent le schéma, sèment les catégories et habitudes par
défaut, ajoutent le profil/journal et le module sport, puis sèment 11 exercices
de bibliothèque. La dernière migration est `0014_seed_exercise_library.py`.

### 10. [`planner/tests.py`](C:/Users/DELL/Desktop/personnel/MyDay/planner/tests.py)

Suite Django de 21 tests couvrant le rendu des pages, tâches, filtres,
calendrier, habitudes, journal, import/export, sport, séries, images et
bibliothèque d'exercices. Les tests passent dans l'environnement observé.

### 11. [`templates/planner/base.html`](C:/Users/DELL/Desktop/personnel/MyDay/templates/planner/base.html)

Layout commun : navigation latérale, en-tête, messages, date française,
avatar, image décorative et inclusion des assets statiques.

### 12. [`static/planner/app.css`](C:/Users/DELL/Desktop/personnel/MyDay/static/planner/app.css)

Feuille de style globale pastel, composants de cartes/formulaires/tableaux,
grilles de planning/sport et media queries mobile/tablette.

### 13. [`static/planner/app.js`](C:/Users/DELL/Desktop/personnel/MyDay/static/planner/app.js)

Seul comportement JavaScript global : intercepte les clics des éléments
`data-confirm` et annule l'action si `window.confirm()` est refusé.

### 14. [`db.sqlite3`](C:/Users/DELL/Desktop/personnel/MyDay/db.sqlite3)

Base de développement active. Elle contient les tables Django standard et les
13 tables `planner_*`, avec les volumes indiqués en section 4. Aucun schéma
SQL externe ou fichier de seed indépendant n'a été trouvé.

### 15. [`Lancer_MyDay.bat`](C:/Users/DELL/Desktop/personnel/MyDay/Lancer_MyDay.bat)

Script Windows de démarrage : vérifie `.venv`, l'active, ouvre le navigateur
sur `127.0.0.1:8000` après trois secondes et lance le serveur Django.
