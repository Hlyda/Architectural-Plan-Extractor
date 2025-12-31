# 🚀 Guide de Démarrage Rapide

## Installation en 5 minutes

### 1. Prérequis
```bash
# Vérifier Python
python --version  # Doit être 3.10+

# Note: Poppler n'est PAS obligatoire !
# Le projet utilise PyMuPDF par défaut qui ne nécessite aucune installation.
# Si vous voulez utiliser pdf2image (optionnel), voir docs/INSTALLATION_POPPLER.md
```

### 2. Installation du projet
```bash
# Cloner ou naviguer vers le projet
cd architectural-plan-extractor

# Créer l'environnement virtuel
python -m venv venv

# Activer l'environnement
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt
```

### 3. Configuration
```bash
# Copier le fichier d'exemple
copy .env.example .env  # Windows
# ou
cp .env.example .env    # Linux/Mac

# Éditer .env avec vos clés API (optionnel pour débuter)
# Au minimum, vous pouvez commencer sans clés API pour tester
```

### 4. Test rapide avec Streamlit
```bash
# Lancer l'interface
streamlit run frontend/streamlit_app.py
```

L'interface s'ouvrira dans votre navigateur à `http://localhost:8501`

## Premiers pas

### Test 1: Extraction depuis PDF

1. Dans Streamlit, sélectionner "Extraction PDF"
2. Télécharger un PDF de plan architectural
3. Cliquer sur "Lancer l'extraction"
4. Visualiser les résultats

### Test 2: Génération de données (nécessite clé API)

```bash
# Générer 10 scénarios de test
python scripts/generate_synthetic_data.py --count 10 --output data/synthetic
```

### Test 3: Entraînement YOLO (nécessite données annotées)

```bash
# Préparer le dataset (voir section suivante)
python scripts/train_yolo.py --task detect --data data/dataset/data.yaml --epochs 10
```

## Préparation des données

### Option 1: Utiliser des données existantes

1. Placer des PDF dans `data/raw/`
2. Extraire les images:
```bash
python scripts/extract_from_pdf.py --input data/raw/plan.pdf --output data/processed
```

### Option 2: Générer des données synthétiques

```bash
# Générer 100 scénarios
python scripts/generate_synthetic_data.py --count 100 --generate-images
```

### Option 3: Annoter avec Label Studio

1. Lancer Label Studio:
```bash
docker-compose -f docker/docker-compose.yml up label-studio
```

2. Ouvrir http://localhost:8080
3. Créer un projet
4. Importer des images
5. Annoter manuellement

## Structure des données YOLO

Pour entraîner YOLO, organisez vos données ainsi:

```
data/dataset/
├── train/
│   ├── images/
│   └── labels/
├── val/
│   ├── images/
│   └── labels/
└── test/
    ├── images/
    └── labels/
```

Format des labels (YOLO):
```
class_id center_x center_y width height
```

## Commandes utiles

### Extraction
```bash
python scripts/extract_from_pdf.py --input plan.pdf --output output/ --format both
```

### Génération
```bash
python scripts/generate_synthetic_data.py --count 1000 --provider anthropic
```

### Entraînement
```bash
python scripts/train_yolo.py --task detect --data data/dataset/data.yaml --epochs 100 --device cuda
```

### Snowflake (optionnel)
```bash
python scripts/setup_snowflake.py
```

## Dépannage rapide

### Erreur: "Module not found"
```bash
pip install -r requirements.txt
```

### Erreur: "CUDA out of memory"
Réduire la taille du batch:
```bash
python scripts/train_yolo.py --batch 8
```

### Erreur: "PDF not found"
Vérifier le chemin du fichier et utiliser des chemins absolus si nécessaire.

### Streamlit ne démarre pas
```bash
pip install streamlit --upgrade
streamlit run frontend/streamlit_app.py
```

## Prochaines étapes

1. ✅ Installation complète
2. ✅ Test avec Streamlit
3. 📝 Collecter des données (PDF ou génération)
4. 🏷️ Annoter les données (Label Studio)
5. 🎯 Entraîner un modèle YOLO
6. 🚀 Utiliser le modèle pour extraction

## Ressources

- [Cahier des charges](docs/CAHIER_DES_CHARGES.md)
- [Guide d'utilisation](docs/GUIDE_UTILISATION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Projets similaires](PROJETS_SIMILAIRES.md)

## Support

- Vérifier les logs dans `logs/app.log`
- Consulter la documentation dans `docs/`
- Explorer les exemples dans `notebooks/` (si disponibles)

