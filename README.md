# — Système de Gestion des Stages \& Soutenances

## Application Django + Oracle Database

## Une application éducative, dans le contexte de l'apprentissage d'Oracle.

\---

## 🗂 Structure du projet

```
stagaire/
├── stagaire/            ← Configuration principale (settings, urls, wsgi)
├── utilisateur/         ← Auth, login/logout, gestion comptes
├── etudiant/            ← CRUD étudiants
├── encadreur/           ← CRUD encadreurs
├── stage/               ← CRUD stages + validation via PKG\_STAGES
├── entreprise/          ← CRUD entreprises
├── soutenance/          ← Planification, ouverture, fermeture, évaluations
├── jury/                ← Composition des jurys
├── audit\_log/           ← Lecture du journal d'audit Oracle
├── templates/           ← Templates HTML (base + par module)
├── static/css/          ← main.css (thème navy \& or)
└── manage.py
```

\---

## ⚙️ Installation

### 1\. Prérequis

```bash
pip install django oracledb
```

### 2\. Configurer la base Oracle

Dans `stagaire/settings.py`, modifier :

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.oracle',
        'NAME': 'localhost:1521/XEPDB1',  
        'USER': '\*\*\*\*\*\*',                 
        'PASSWORD': '\*\*\*\*\*\*\*\*\*',           
    }
}
```

``

### . Lancer le serveur

```bash
python manage.py runserver
```

Accéder à : **http://localhost:8000**

\---

## 🔐 Authentification

\---

> Seuls les comptes avec `actif = 1` peuvent se connecter.

\---

## 📋 Fonctionnalités

### Toutes les entités supportent :

* ✅ **Lister** avec recherche / filtres
* ✅ **Créer** via formulaire
* ✅ **Modifier** les champs
* ✅ **Supprimer** avec confirmation
* ✅ **Voir** le détail complet

### Fonctions spéciales (via `PKG\_STAGES`) :

|Action|URL / bouton|
|-|-|
|Créer un étudiant|`etudiant/new/`|
|Valider un stage|`stage/<id>/valider/`|
|Planifier une soutenance|`soutenance/new/`|
|Ouvrir une soutenance|Bouton ▶ sur la page détail|
|Fermer \& calculer la note|Bouton ⏹ sur la page détail|
|Enregistrer une évaluation|Formulaire inline (rôle encadreur, soutenance en\_cours)|
|Activer / désactiver un compte|`users/<id>/toggle/`|



\---

## 🎨 Design

* Thème **navy \& or** (Playfair Display + DM Sans)
* Responsive — sidebar fixe sur desktop
* Badges colorés par statut
* Aucune dépendance externe JS (Bootstrap-free)

\---

## ⚠️ Notes importantes

* Les tables Oracle sont gérées par le script SQL fourni — **`managed = False`** dans tous les modèles Django.
* Les triggers Oracle (unicité stage actif, validation soutenance, audit…) s'appliquent automatiquement.
* Le mot de passe est stocké en clair dans la table `UTILISATEUR` (comme défini dans le script SQL initial). Pour la production, ajouter un hashage.

\---

