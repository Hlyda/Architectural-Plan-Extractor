# 🚀 Guide : Publier le Projet sur GitHub

## 📋 Étapes pour créer le repository et pousser le code

### Étape 1 : Créer le repository sur GitHub

1. **Aller sur GitHub** : https://github.com
2. **Cliquer sur le "+" en haut à droite** → "New repository"
3. **Remplir les informations** :
   - **Repository name** : `architectural-plan-extractor`
   - **Description** : `Extraction automatique de plans numériques à partir de PDF d'architecte avec YOLO v11 et Computer Vision`
   - **Visibilité** : Public (recommandé) ou Private
   - **NE PAS** cocher "Initialize with README" (on a déjà un README)
   - **NE PAS** ajouter .gitignore ou license (on a déjà)
4. **Cliquer "Create repository"**

### Étape 2 : Initialiser Git localement

Ouvrir un terminal dans le dossier du projet et exécuter :

```bash
# Se placer dans le dossier du projet
cd c:\Users\dell\architectural-plan-extractor

# Initialiser Git (si pas déjà fait)
git init

# Vérifier que .gitignore est présent
# (il devrait déjà être là)
```

### Étape 3 : Ajouter tous les fichiers

```bash
# Ajouter tous les fichiers (sauf ceux dans .gitignore)
git add .

# Vérifier ce qui va être commité
git status
```

### Étape 4 : Premier commit

```bash
# Créer le commit initial
git commit -m "Initial commit: Extraction de plans architecturaux avec YOLO v11

- Extraction PDF vers images
- Détection d'éléments architecturaux (murs, portes, fenêtres)
- Génération de données synthétiques via LLM
- Export vers formats CAD (DXF/DWG)
- Interface Streamlit
- Intégration Snowflake
- Active Learning avec YOLO
- Documentation complète"
```

### Étape 5 : Lier au repository GitHub

```bash
# Remplacer USERNAME par votre nom d'utilisateur GitHub
git remote add origin https://github.com/USERNAME/architectural-plan-extractor.git

# Vérifier que c'est bien lié
git remote -v
```

### Étape 6 : Pousser le code

```bash
# Renommer la branche principale en main (si nécessaire)
git branch -M main

# Pousser le code vers GitHub
git push -u origin main
```

Si GitHub demande une authentification :
- Utiliser un **Personal Access Token** (pas votre mot de passe)
- Ou utiliser **GitHub CLI** (`gh auth login`)

---

## 🔐 Authentification GitHub

### Option 1 : Personal Access Token (Recommandé)

1. **Aller sur** : https://github.com/settings/tokens
2. **Cliquer "Generate new token"** → "Generate new token (classic)"
3. **Remplir** :
   - Note : `architectural-plan-extractor`
   - Expiration : Selon votre préférence
   - Scopes : Cocher `repo` (accès complet aux repositories)
4. **Générer et copier le token**
5. **Lors du push**, utiliser le token comme mot de passe

### Option 2 : GitHub CLI

```bash
# Installer GitHub CLI
# Windows: winget install GitHub.cli
# Ou télécharger depuis https://cli.github.com

# Se connecter
gh auth login

# Puis push normalement
git push -u origin main
```

### Option 3 : SSH (Avancé)

```bash
# Générer une clé SSH
ssh-keygen -t ed25519 -C "votre_email@example.com"

# Ajouter à GitHub : Settings → SSH and GPG keys → New SSH key

# Utiliser l'URL SSH au lieu de HTTPS
git remote set-url origin git@github.com:USERNAME/architectural-plan-extractor.git
```

---

## ✅ Vérification

Après le push, vérifier sur GitHub :
- ✅ Tous les fichiers sont présents
- ✅ Le README s'affiche correctement
- ✅ Le .gitignore fonctionne (pas de .env, venv/, etc.)
- ✅ La structure du projet est claire

---

## 📝 Commandes complètes (copier-coller)

```bash
# 1. Initialiser Git
cd c:\Users\dell\architectural-plan-extractor
git init

# 2. Ajouter les fichiers
git add .

# 3. Commit
git commit -m "Initial commit: Extraction de plans architecturaux avec YOLO v11"

# 4. Lier au repo GitHub (remplacer USERNAME)
git remote add origin https://github.com/USERNAME/architectural-plan-extractor.git

# 5. Pousser
git branch -M main
git push -u origin main
```

---

## 🎯 Après la publication

### Ajouter des informations au README

Vous pouvez ajouter :
- Badges (build status, license, etc.)
- Screenshots de l'interface
- Liens vers la documentation
- Exemples d'utilisation

### Créer une release

1. Aller sur GitHub → Releases → "Create a new release"
2. Tag : `v1.0.0`
3. Titre : `Version 1.0.0 - Initial Release`
4. Description : Résumé des fonctionnalités

### Ajouter des topics

Sur la page du repo GitHub, ajouter des topics :
- `yolo`
- `computer-vision`
- `pdf-extraction`
- `architectural-plans`
- `deep-learning`
- `streamlit`
- `python`

---

## ⚠️ Fichiers à NE PAS commiter

Grâce au `.gitignore`, ces fichiers ne seront **PAS** commités :
- ✅ `.env` (clés API)
- ✅ `venv/` (environnement virtuel)
- ✅ `models/*.pt` (modèles entraînés - trop lourds)
- ✅ `data/raw/*` (PDF bruts)
- ✅ `temp/` (fichiers temporaires)
- ✅ `*.log` (logs)

---

## 🔄 Commandes Git utiles

```bash
# Voir l'état
git status

# Voir les différences
git diff

# Voir l'historique
git log

# Ajouter un fichier spécifique
git add chemin/vers/fichier.py

# Commit avec message détaillé
git commit -m "Description courte

Description détaillée sur plusieurs lignes"

# Pousser les changements
git push

# Récupérer les changements
git pull
```

---

## 📚 Ressources

- **Git Documentation** : https://git-scm.com/doc
- **GitHub Guides** : https://guides.github.com
- **GitHub CLI** : https://cli.github.com

---

## 🆘 Dépannage

### Erreur : "remote origin already exists"
```bash
git remote remove origin
git remote add origin https://github.com/USERNAME/architectural-plan-extractor.git
```

### Erreur : "failed to push some refs"
```bash
# Récupérer d'abord
git pull origin main --allow-unrelated-histories
# Puis push
git push -u origin main
```

### Erreur d'authentification
- Vérifier que vous utilisez un Personal Access Token
- Ou utiliser GitHub CLI : `gh auth login`

