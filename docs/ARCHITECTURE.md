# Architecture Technique

## Vue d'ensemble

Le projet suit une architecture modulaire avec séparation des responsabilités :

```
┌─────────────────────────────────────────────────────────┐
│                  Interface Utilisateur                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │  Streamlit   │  │   FastAPI    │  │  Label Studio│  │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  │
└─────────┼────────────────┼─────────────────┼──────────┘
          │                │                 │
┌─────────▼────────────────▼─────────────────▼──────────┐
│                    Couche Application                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ PDF Processor│  │ Data Generator│ │ YOLO Detector│ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │CAD Exporter  │  │Active Learning│ │Postprocessing│ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└─────────┬──────────────────────────────────────────────┘
          │
┌─────────▼──────────────────────────────────────────────┐
│                    Couche Données                       │
│  ┌──────────────┐  ┌──────────────┐                   │
│  │  Snowflake   │  │  File System │                   │
│  └──────────────┘  └──────────────┘                   │
└────────────────────────────────────────────────────────┘
```

## Modules principaux

### 1. Traitement PDF (`src/data/pdf_processor.py`)

**Responsabilités** :
- Extraction d'images depuis PDF
- Extraction de texte et métadonnées
- Extraction de contenu vectoriel
- Prétraitement d'images

**Technologies** :
- PyMuPDF (fitz) : Lecture PDF
- pdf2image : Conversion PDF → Image
- OpenCV : Prétraitement

### 2. Génération de données (`src/data/data_generator.py`)

**Responsabilités** :
- Génération de scénarios via LLM
- Création d'images synthétiques
- Augmentation de données

**Technologies** :
- Anthropic Claude / OpenAI GPT : Génération de scénarios
- PIL : Génération d'images

### 3. Détection YOLO (`src/models/yolo_detector.py`)

**Responsabilités** :
- Détection d'objets
- Segmentation
- Détection de keypoints

**Technologies** :
- Ultralytics YOLO v11
- PyTorch

### 4. Annotation (`src/annotation/`)

**Responsabilités** :
- Active Learning
- Intégration Label Studio
- Suggestions d'annotations

**Technologies** :
- Label Studio SDK
- YOLO pour suggestions

### 5. Export (`src/export/cad_exporter.py`)

**Responsabilités** :
- Export DXF/DWG
- Export JSON
- Conversion détections → éléments CAD

**Technologies** :
- ezdxf : Génération DXF/DWG

### 6. Base de données (`src/database/snowflake_client.py`)

**Responsabilités** :
- Stockage des données
- Gestion des annotations
- Historique des modèles

**Technologies** :
- Snowflake Connector Python

## Flux de données

### Pipeline d'extraction

```
PDF → Images → Prétraitement → YOLO → Détections → 
Post-processing → Éléments → Export (DXF/JSON)
```

### Pipeline d'entraînement

```
PDFs réels + Scénarios LLM → Images synthétiques → 
Annotation (manuelle/automatique) → Dataset YOLO → 
Entraînement → Modèle → Évaluation
```

### Pipeline d'annotation

```
Image → YOLO (suggestions) → Active Learning → 
Label Studio → Validation → Dataset annoté
```

## Configuration

### Variables d'environnement

Toutes les configurations sont centralisées dans :
- `.env` : Variables d'environnement
- `src/utils/config.py` : Chargement et validation

### Structure des données

```
data/
├── raw/              # PDF bruts
├── processed/        # Images traitées
├── annotated/        # Données annotées
├── synthetic/        # Données générées
└── dataset/          # Dataset YOLO format
    ├── train/
    ├── val/
    └── test/
```

## Déploiement

### Docker

- **YOLO Server** : API FastAPI pour détection
- **Label Studio** : Interface d'annotation

### Local

- **Streamlit** : Interface de test
- **Scripts Python** : Utilitaires CLI

## Sécurité

- Clés API dans `.env` (non versionné)
- Validation des entrées utilisateur
- Gestion des erreurs robuste

## Performance

- **GPU** : Recommandé pour YOLO
- **Mémoire** : Minimum 8GB RAM
- **Stockage** : Espace pour datasets et modèles

## Évolutivité

- Architecture modulaire pour ajout de fonctionnalités
- API REST pour intégration
- Support multi-utilisateurs via Snowflake

