# Cahier des Charges - Extraction de Plans Numériques à partir de PDF

## 1. Vue d'ensemble du projet

### 1.1 Objectif
Créer un outil d'extraction automatique de plans numériques exploitables (format vectoriel ou BIM) à partir de documents PDF d'architecte grâce à la vision par ordinateur et au deep learning.

### 1.2 Contexte
Les plans d'architecte sont souvent disponibles uniquement en format PDF, ce qui limite leur exploitation dans les logiciels de CAO/BIM. Ce projet vise à automatiser la conversion et l'extraction des éléments architecturaux.

## 2. Fonctionnalités principales

### 2.1 Extraction et conversion
- **Entrée** : Fichiers PDF contenant des plans d'architecte
- **Sortie** : 
  - Formats vectoriels : DWG, DXF
  - Format BIM : IFC (futur)
  - JSON structuré avec métadonnées

### 2.2 Reconnaissance d'éléments architecturaux
- Détection et localisation de :
  - Murs (intérieurs, extérieurs)
  - Portes (simple, double, coulissante)
  - Fenêtres (fixe, coulissante, à battants)
  - Escaliers
  - Colonnes
  - Autres éléments structurels

### 2.3 Génération et augmentation de données
- Génération de scénarios variés via LLM
- Création d'images synthétiques de plans
- Augmentation de données pour l'entraînement

### 2.4 Annotation et labelisation
- Annotation manuelle via Label Studio
- Annotation automatique via YOLO
- Active Learning pour améliorer les annotations

## 3. Architecture technique

### 3.1 Stack technologique

#### Vision par ordinateur
- **YOLO v11** : Détection d'objets, segmentation, keypoints
- **OpenCV** : Traitement d'images
- **Albumentations** : Augmentation de données

#### Deep Learning
- **PyTorch** : Framework principal
- **Ultralytics** : YOLO v11
- **Sentence Transformers** : Embeddings pour Computer Vision

#### LLM et génération
- **Anthropic Claude** / **OpenAI GPT** : Génération de scénarios
- **LangChain** : Orchestration LLM

#### Traitement PDF
- **PyMuPDF (fitz)** : Extraction de contenu PDF
- **pdf2image** : Conversion PDF en images
- **pypdfium2** : Alternative pour extraction

#### Export CAD/BIM
- **ezdxf** : Génération de fichiers DXF/DWG
- **IFC** : Bibliothèque pour export BIM (futur)

#### Base de données
- **Snowflake** : Stockage et gestion des données
- **SQLAlchemy** : ORM

#### Interface utilisateur
- **Streamlit** : Interface de test et démonstration
- **FastAPI** : API backend

#### Annotation
- **Label Studio** : Interface d'annotation
- **YOLO Docker Server** : Backend pour active learning

### 3.2 Architecture système

```
┌─────────────────────────────────────────────────────────┐
│                    Interface Streamlit                    │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│                    FastAPI Backend                       │
└──────┬──────────────┬──────────────┬────────────────────┘
       │              │              │
┌──────▼──────┐ ┌─────▼─────┐ ┌─────▼────────────┐
│  PDF        │ │  YOLO     │ │  Data Generation │
│  Processor  │ │  Models   │ │  (LLM)          │
└──────┬──────┘ └─────┬─────┘ └─────┬────────────┘
       │              │              │
┌──────▼──────────────▼──────────────▼──────────────┐
│              Snowflake Database                     │
└─────────────────────────────────────────────────────┘
```

## 4. Flux de traitement

### 4.1 Pipeline principal

1. **Réception PDF** → Conversion en images haute résolution
2. **Préprocessing** → Nettoyage, normalisation, amélioration
3. **Détection** → YOLO détecte les éléments architecturaux
4. **Segmentation** → Segmentation précise des éléments
5. **Keypoints** → Extraction des points clés (angles, centres)
6. **Post-processing** → Reconstruction vectorielle
7. **Export** → Génération DWG/DXF/JSON

### 4.2 Pipeline d'entraînement

1. **Collecte de données** → PDF réels ou synthétiques
2. **Génération de scénarios** → LLM génère des paramètres JSON
3. **Génération d'images** → Création d'images synthétiques
4. **Annotation** → Manuelle (Label Studio) ou automatique (YOLO)
5. **Active Learning** → YOLO suggère des annotations
6. **Entraînement** → Fine-tuning YOLO sur données annotées
7. **Évaluation** → Métriques de performance

## 5. Spécifications techniques

### 5.1 Formats supportés

#### Entrée
- PDF (versions 1.4 à 2.0)
- Images : PNG, JPEG (si conversion préalable)

#### Sortie
- DWG (via ezdxf)
- DXF (via ezdxf)
- JSON (métadonnées structurées)
- IFC (futur)

### 5.2 Performances attendues

- **Précision de détection** : > 85% (mAP@0.5)
- **Temps de traitement** : < 30 secondes par plan (A4)
- **Taux de reconnaissance** : > 80% des éléments correctement identifiés

### 5.3 Contraintes

- **Résolution minimale** : 300 DPI recommandé
- **Taille maximale** : 50 MB par PDF
- **Éléments supportés** : Portes, fenêtres, murs (phase 1)

## 6. Gestion des données

### 6.1 Structure Snowflake

#### Tables principales
- `raw_pdfs` : Fichiers PDF bruts
- `processed_images` : Images extraites des PDF
- `annotations` : Annotations manuelles/automatiques
- `model_predictions` : Prédictions des modèles
- `training_data` : Données d'entraînement
- `model_versions` : Versions des modèles
- `synthetic_data` : Données générées

### 6.2 Schéma de données

```sql
-- Exemple de schéma
CREATE TABLE annotations (
    id VARCHAR PRIMARY KEY,
    image_id VARCHAR,
    element_type VARCHAR,  -- door, window, wall, etc.
    bbox JSON,  -- [x1, y1, x2, y2]
    segmentation JSON,
    keypoints JSON,
    confidence FLOAT,
    created_at TIMESTAMP
);
```

## 7. Méthodologie de développement

### 7.1 Phase 1 : Préparation (Semaines 1-2)
- [x] Setup environnement
- [x] Collecte de données initiales
- [x] Configuration Snowflake
- [x] Setup Label Studio

### 7.2 Phase 2 : Génération de données (Semaines 3-4)
- [ ] Développement module LLM pour génération de scénarios
- [ ] Création d'images synthétiques
- [ ] Annotation initiale (100-200 plans)

### 7.3 Phase 3 : Modèles (Semaines 5-8)
- [ ] Fine-tuning YOLO détection
- [ ] Fine-tuning YOLO segmentation
- [ ] Fine-tuning YOLO keypoints
- [ ] Évaluation et optimisation

### 7.4 Phase 4 : Automatisation (Semaines 9-10)
- [ ] Intégration active learning
- [ ] Pipeline d'annotation automatique
- [ ] Dockerisation YOLO server

### 7.5 Phase 5 : Interface et export (Semaines 11-12)
- [ ] Développement interface Streamlit
- [ ] Module d'export DWG/DXF
- [ ] Tests et validation

## 8. Outils et ressources

### 8.1 Projets similaires (références)

1. **BIMiFy** : Conversion PDF vers BIM
   - https://www.hexabim.com/pulse/comment-inex-transforme-les-plans-pdf-en-maquettes-bim

2. **PDF-Extract-Kit** : Extraction de contenu PDF
   - https://github.com/OpenDataLab/PDF-Extract-Kit

3. **Deepdoctection** : Framework d'extraction de documents
   - https://github.com/deepdoctection/deepdoctection

4. **VectorGraphNET** : Segmentation de dessins techniques
   - https://arxiv.org/abs/2410.01336

### 8.2 Datasets publics

- **FloorplanCAD Dataset** : Plans d'étage annotés
- **Architectural Plan Dataset** : Divers plans architecturaux
- **Open Datasets** : Kaggle, Papers with Code

### 8.3 Tutoriels et ressources

- **YOLO v11 Documentation** : https://docs.ultralytics.com
- **Label Studio** : https://labelstud.io/guide
- **Streamlit** : https://docs.streamlit.io
- **Snowflake** : https://docs.snowflake.com

## 9. Métriques de succès

### 9.1 Métriques techniques
- mAP@0.5 > 85%
- F1-Score > 0.80
- Temps de traitement < 30s/plan
- Taux de conversion réussie > 90%

### 9.2 Métriques fonctionnelles
- Support d'au moins 5 types d'éléments
- Export fonctionnel vers DWG/DXF
- Interface utilisable sans formation technique

## 10. Risques et mitigation

### 10.1 Risques techniques
- **Qualité des PDF** : PDF scannés de mauvaise qualité
  - *Mitigation* : Préprocessing avancé, OCR si nécessaire
  
- **Variabilité des plans** : Styles différents selon architectes
  - *Mitigation* : Augmentation de données, fine-tuning extensif

### 10.2 Risques de données
- **Manque de données annotées** : Coût élevé d'annotation
  - *Mitigation* : Génération synthétique, active learning

## 11. Évolutions futures

- Support format BIM (IFC)
- Reconnaissance de texte (dimensions, annotations)
- Support 3D
- Intégration avec Revit, AutoCAD
- API publique
- Interface web complète

## 12. Livrables

1. Code source complet (GitHub)
2. Documentation technique
3. Modèles entraînés
4. Interface Streamlit fonctionnelle
5. Docker containers
6. Guide d'utilisation
7. Rapport de performance

