#!/bin/bash
# Script pour initialiser Git et préparer le push vers GitHub
# Usage: chmod +x SETUP_GITHUB.sh && ./SETUP_GITHUB.sh

echo "========================================"
echo "Setup GitHub pour architectural-plan-extractor"
echo "========================================"
echo ""

# Vérifier si Git est installé
if ! command -v git &> /dev/null; then
    echo "[ERREUR] Git n'est pas installé!"
    echo "Installez Git depuis: https://git-scm.com/downloads"
    exit 1
fi

echo "[OK] Git est installé"
echo ""

# Vérifier si on est dans le bon dossier
if [ ! -d "src" ]; then
    echo "[ERREUR] Ce script doit être exécuté dans le dossier du projet"
    exit 1
fi

echo "[OK] Dossier du projet détecté"
echo ""

# Initialiser Git si pas déjà fait
if [ ! -d ".git" ]; then
    echo "Initialisation de Git..."
    git init
    echo "[OK] Git initialisé"
else
    echo "[OK] Git déjà initialisé"
fi
echo ""

# Vérifier .gitignore
if [ ! -f ".gitignore" ]; then
    echo "[ATTENTION] .gitignore non trouvé!"
else
    echo "[OK] .gitignore présent"
fi
echo ""

# Afficher les fichiers qui seront ajoutés
echo "Fichiers qui seront ajoutés:"
git status --short
echo ""

# Demander confirmation
read -p "Voulez-vous ajouter tous les fichiers et créer le commit? (o/n): " confirm
if [ "$confirm" != "o" ] && [ "$confirm" != "O" ]; then
    echo "Opération annulée"
    exit 0
fi

# Ajouter les fichiers
echo ""
echo "Ajout des fichiers..."
git add .
echo "[OK] Fichiers ajoutés"
echo ""

# Créer le commit
echo "Création du commit..."
git commit -m "Initial commit: Extraction de plans architecturaux avec YOLO v11

- Extraction PDF vers images
- Détection d'éléments architecturaux (murs, portes, fenêtres)
- Génération de données synthétiques via LLM
- Export vers formats CAD (DXF/DWG)
- Interface Streamlit
- Intégration Snowflake
- Active Learning avec YOLO
- Documentation complète"
echo "[OK] Commit créé"
echo ""

# Instructions pour lier au repo GitHub
echo "========================================"
echo "PROCHAINES ÉTAPES:"
echo "========================================"
echo ""
echo "1. Créer un nouveau repository sur GitHub:"
echo "   https://github.com/new"
echo ""
echo "2. Nom du repository: architectural-plan-extractor"
echo ""
echo "3. NE PAS initialiser avec README, .gitignore ou license"
echo ""
echo "4. Après création, exécuter ces commandes:"
echo ""
echo "   git remote add origin https://github.com/VOTRE_USERNAME/architectural-plan-extractor.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "========================================"

