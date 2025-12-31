@echo off
REM Script pour initialiser Git et préparer le push vers GitHub
REM Usage: Double-cliquer sur ce fichier ou exécuter dans PowerShell

echo ========================================
echo Setup GitHub pour architectural-plan-extractor
echo ========================================
echo.

REM Vérifier si Git est installé
git --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Git n'est pas installe!
    echo Installez Git depuis: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo [OK] Git est installe
echo.

REM Vérifier si on est dans le bon dossier
if not exist "src" (
    echo [ERREUR] Ce script doit etre execute dans le dossier du projet
    pause
    exit /b 1
)

echo [OK] Dossier du projet detecte
echo.

REM Initialiser Git si pas déjà fait
if not exist ".git" (
    echo Initialisation de Git...
    git init
    echo [OK] Git initialise
) else (
    echo [OK] Git deja initialise
)
echo.

REM Vérifier .gitignore
if not exist ".gitignore" (
    echo [ATTENTION] .gitignore non trouve!
) else (
    echo [OK] .gitignore present
)
echo.

REM Afficher les fichiers qui seront ajoutés
echo Fichiers qui seront ajoutés:
git status --short
echo.

REM Demander confirmation
set /p confirm="Voulez-vous ajouter tous les fichiers et creer le commit? (o/n): "
if /i not "%confirm%"=="o" (
    echo Operation annulee
    pause
    exit /b 0
)

REM Ajouter les fichiers
echo.
echo Ajout des fichiers...
git add .
echo [OK] Fichiers ajoutes
echo.

REM Créer le commit
echo Creation du commit...
git commit -m "Initial commit: Extraction de plans architecturaux avec YOLO v11

- Extraction PDF vers images
- Detection d'elements architecturaux (murs, portes, fenetres)
- Generation de donnees synthetiques via LLM
- Export vers formats CAD (DXF/DWG)
- Interface Streamlit
- Integration Snowflake
- Active Learning avec YOLO
- Documentation complete"
echo [OK] Commit cree
echo.

REM Instructions pour lier au repo GitHub
echo ========================================
echo PROCHAINES ETAPES:
echo ========================================
echo.
echo 1. Creer un nouveau repository sur GitHub:
echo    https://github.com/new
echo.
echo 2. Nom du repository: architectural-plan-extractor
echo.
echo 3. NE PAS initialiser avec README, .gitignore ou license
echo.
echo 4. Apres creation, executer ces commandes:
echo.
echo    git remote add origin https://github.com/VOTRE_USERNAME/architectural-plan-extractor.git
echo    git branch -M main
echo    git push -u origin main
echo.
echo ========================================
echo.
pause

