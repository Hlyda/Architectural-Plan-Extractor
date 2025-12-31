# Extraction de Plans Numériques à partir de PDF

Outil d'extraction automatique de plans numériques exploitables (format vectoriel ou BIM) à partir de documents PDF d'architecte grâce à la vision par ordinateur et au deep learning.

## 🚀 Fonctionnalités

- **Extraction automatique** : Conversion PDF → DWG/DXF/JSON
- **Reconnaissance d'éléments** : Détection de portes, fenêtres, murs, etc.
- **Génération de données** : Création de données synthétiques via LLM
- **Active Learning** : Annotation automatique avec YOLO
- **Interface Streamlit** : Test et visualisation des résultats
- **Intégration Snowflake** : Stockage et gestion des données

## 📋 Prérequis

- Python 3.10+
- CUDA (optionnel, pour GPU)
- Docker (optionnel, pour YOLO server et Label Studio)
- Compte Snowflake (optionnel)
- Poppler (optionnel, pour pdf2image - le projet utilise PyMuPDF par défaut)

## 🛠️ Installation

```bash
# Cloner le repository
git clone https://github.com/VOTRE_USERNAME/architectural-plan-extractor.git
cd architectural-plan-extractor

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt

# Configurer les variables d'environnement
cp .env.example .env
# Éditer .env avec vos clés API
```

## ⚙️ Configuration

Créer un fichier `.env` :

```env
# LLM
ANTHROPIC_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here

# Snowflake
SNOWFLAKE_ACCOUNT=your_account
SNOWFLAKE_USER=your_user
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_WAREHOUSE=your_warehouse
SNOWFLAKE_DATABASE=your_database
SNOWFLAKE_SCHEMA=your_schema

# Label Studio
LABEL_STUDIO_URL=http://localhost:8080
LABEL_STUDIO_API_KEY=your_key_here
```

## 🎯 Utilisation

### Interface Streamlit

```bash
streamlit run frontend/streamlit_app.py
```

### Génération de données synthétiques

```bash
python scripts/generate_synthetic_data.py --count 1000 --output data/synthetic
```

### Entraînement YOLO

```bash
python scripts/train_yolo.py --task detection --data data/dataset --epochs 100
```

### Extraction depuis PDF

```bash
python scripts/extract_from_pdf.py --input path/to/plan.pdf --output path/to/output.dwg
```

## 📁 Structure du projet

```
architectural-plan-extractor/
├── data/                  # Données
│   ├── raw/              # PDF bruts
│   ├── processed/        # Images traitées
│   ├── annotated/        # Données annotées
│   ├── synthetic/        # Données générées
│   └── dataset/          # Dataset YOLO
├── src/                   # Code source
│   ├── data/             # Génération de données
│   ├── models/           # Modèles YOLO
│   ├── annotation/       # Annotation automatique
│   ├── postprocessing/   # Post-traitement
│   ├── export/           # Export DWG/DXF
│   ├── database/         # Intégration Snowflake
│   └── utils/            # Utilitaires
├── frontend/             # Interface Streamlit
├── docker/               # Configuration Docker
├── scripts/              # Scripts utilitaires
├── tests/                # Tests
└── docs/                 # Documentation
```

## 🔧 Technologies utilisées

- **YOLO v11** : Détection, segmentation, keypoints
- **PyTorch** : Deep Learning
- **LLM (Claude/GPT)** : Génération de scénarios
- **Snowflake** : Base de données
- **Streamlit** : Interface utilisateur
- **Label Studio** : Annotation
- **ezdxf** : Export CAD

## 📚 Documentation

- [Cahier des charges](docs/CAHIER_DES_CHARGES.md)
- [Guide d'utilisation](docs/GUIDE_UTILISATION.md)
- [Architecture technique](docs/ARCHITECTURE.md)

## 🤝 Contribution

Les contributions sont les bienvenues ! Veuillez ouvrir une issue ou une pull request.

## 📄 Licence

MIT License

## 🙏 Remerciements

- Projets inspirants : BIMiFy, PDF-Extract-Kit, Deepdoctection
- Communauté YOLO/Ultralytics
- Label Studio

