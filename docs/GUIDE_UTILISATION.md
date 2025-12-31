# Guide d'utilisation

## Installation

### Prérequis
- Python 3.10+
- CUDA (optionnel, pour GPU)
- Docker (pour YOLO server et Label Studio)

### Étapes d'installation

1. **Cloner le repository**
```bash
git clone <repository-url>
cd architectural-plan-extractor
```

2. **Créer un environnement virtuel**
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

4. **Configurer les variables d'environnement**
```bash
cp .env.example .env
# Éditer .env avec vos clés API
```

## Utilisation

### 1. Interface Streamlit

Lancer l'interface de test :
```bash
streamlit run frontend/streamlit_app.py
```

L'interface permet de :
- Télécharger et traiter des PDF
- Visualiser les détections
- Générer des données synthétiques
- Tester l'annotation automatique

### 2. Génération de données synthétiques

```bash
python scripts/generate_synthetic_data.py \
    --count 1000 \
    --output data/synthetic \
    --provider anthropic \
    --generate-images
```

### 3. Extraction depuis PDF

```bash
python scripts/extract_from_pdf.py \
    --input path/to/plan.pdf \
    --output output/ \
    --format both \
    --task detect \
    --confidence 0.25 \
    --preprocess
```

### 4. Entraînement YOLO

```bash
python scripts/train_yolo.py \
    --task detect \
    --data data/dataset/data.yaml \
    --epochs 100 \
    --batch 16 \
    --device cuda
```

### 5. Initialisation Snowflake

```bash
python scripts/setup_snowflake.py
```

## Docker

### Lancer les services

```bash
cd docker
docker-compose up -d
```

Services disponibles :
- YOLO Server : http://localhost:8000
- Label Studio : http://localhost:8080

## Workflow complet

### Phase 1 : Collecte de données

1. Placer les PDF dans `data/raw/`
2. Extraire les images :
```bash
python scripts/extract_from_pdf.py --input data/raw/plan1.pdf
```

### Phase 2 : Génération de données synthétiques

```bash
python scripts/generate_synthetic_data.py --count 1000 --generate-images
```

### Phase 3 : Annotation

1. Lancer Label Studio :
```bash
docker-compose -f docker/docker-compose.yml up label-studio
```

2. Créer un projet dans Label Studio
3. Importer les images
4. Annoter manuellement ou utiliser les suggestions automatiques

### Phase 4 : Entraînement

```bash
python scripts/train_yolo.py --task detect --data data/dataset/data.yaml --epochs 100
```

### Phase 5 : Utilisation

Utiliser l'interface Streamlit ou les scripts pour traiter de nouveaux PDF.

## Formats de sortie

### DXF
Format vectoriel compatible avec AutoCAD, LibreCAD, etc.

### JSON
Format structuré avec métadonnées :
```json
{
  "metadata": {
    "source_pdf": "plan.pdf",
    "page": 1
  },
  "elements": {
    "walls": [...],
    "doors": [...],
    "windows": [...]
  }
}
```

## Troubleshooting

### Erreur de mémoire GPU
Réduire la taille du batch :
```bash
python scripts/train_yolo.py --batch 8
```

### Erreur de connexion Snowflake
Vérifier les credentials dans `.env`

### Modèle YOLO non trouvé
Le script utilisera automatiquement un modèle pré-entraîné si le modèle personnalisé n'existe pas.

