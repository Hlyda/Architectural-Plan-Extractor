# 🎯 Pourquoi 0 Éléments Détectés ? - Guide d'Entraînement

## ❓ Problème : 0 éléments détectés

### Cause principale

Le modèle YOLO pré-entraîné par défaut (`yolo11n.pt`) est entraîné sur le dataset **COCO** qui contient :
- ✅ Personnes, voitures, animaux, objets du quotidien
- ❌ **PAS** de murs, portes, fenêtres architecturaux

**Résultat** : Le modèle ne reconnaît pas les éléments de plans architecturaux, d'où 0 détections.

---

## ✅ Solutions

### Solution 1 : Entraîner un modèle personnalisé (Recommandé)

C'est la seule façon d'obtenir de bonnes détections sur des plans architecturaux.

#### Étape 1 : Préparer les données

1. **Collecter des PDF de plans** :
   - Placer dans `data/raw/`
   - Extraire les images : `python scripts/extract_from_pdf.py --input data/raw/plan.pdf`

2. **Annoter les images** :
   - Utiliser Label Studio (voir ci-dessous)
   - OU annoter manuellement au format YOLO

#### Étape 2 : Organiser le dataset

Structure requise :
```
data/dataset/
├── train/
│   ├── images/
│   │   ├── img001.jpg
│   │   └── ...
│   └── labels/
│       ├── img001.txt
│       └── ...
├── val/
│   ├── images/
│   └── labels/
└── labels/
└── test/
    ├── images/
    └── labels/
```

Format des labels (`img001.txt`) :
```
class_id center_x center_y width height
0 0.5 0.5 0.2 0.3
1 0.7 0.3 0.15 0.2
```

Où :
- `class_id` : 0=wall, 1=door, 2=window, 3=column, 4=stairs
- Coordonnées normalisées (0.0 à 1.0)

#### Étape 3 : Configurer data.yaml

Vérifier `data/dataset/data.yaml` :
```yaml
path: data/dataset
train: train/images
val: val/images
test: test/images

names:
  0: wall
  1: door
  2: window
  3: column
  4: stairs

nc: 5
```

#### Étape 4 : Entraîner le modèle

```bash
python scripts/train_yolo.py \
    --task detect \
    --data data/dataset/data.yaml \
    --epochs 100 \
    --batch 16 \
    --device cuda  # ou cpu si pas de GPU
```

#### Étape 5 : Utiliser le modèle entraîné

Le meilleur modèle sera sauvegardé dans `models/detection/weights/best.pt`

Mettre à jour `.env` :
```env
YOLO_MODEL_PATH=models/detection/weights/best.pt
```

---

### Solution 2 : Utiliser Label Studio pour annotation

#### Installation et lancement

```bash
# Via Docker (recommandé)
docker-compose -f docker/docker-compose.yml up label-studio

# Ou via pip
pip install label-studio
label-studio
```

#### Créer un projet

1. Ouvrir http://localhost:8080
2. Créer un nouveau projet
3. Configurer les labels :
   - wall (mur)
   - door (porte)
   - window (fenêtre)
   - column (colonne)
   - stairs (escalier)

#### Annoter

1. Importer les images depuis `data/processed/`
2. Annoter manuellement en dessinant des rectangles
3. Exporter au format YOLO

#### Export YOLO

Dans Label Studio :
1. Aller dans "Export"
2. Sélectionner "YOLO"
3. Télécharger et extraire dans `data/dataset/`

---

### Solution 3 : Générer des données synthétiques (pour commencer)

Si vous n'avez pas encore de données réelles :

```bash
# Générer 100 scénarios
python scripts/generate_synthetic_data.py \
    --count 100 \
    --generate-images \
    --output data/synthetic
```

Puis annoter ces images synthétiques (plus rapide que des plans réels).

---

## 📊 Combien de données faut-il ?

### Minimum recommandé :
- **100-200 images annotées** pour commencer
- Répartition : 70% train, 20% val, 10% test

### Pour de bonnes performances :
- **500-1000 images annotées**
- Variété importante (différents styles de plans)

---

## 🚀 Workflow Complet

### Phase 1 : Collecte (1-2 semaines)
1. Collecter 50-100 PDF de plans
2. Extraire les images
3. Sélectionner les meilleures images

### Phase 2 : Annotation (2-4 semaines)
1. Installer Label Studio
2. Annoter 100-200 images
3. Vérifier la qualité des annotations

### Phase 3 : Entraînement (quelques heures)
1. Organiser le dataset
2. Lancer l'entraînement
3. Évaluer les résultats

### Phase 4 : Amélioration
1. Tester sur de nouveaux plans
2. Identifier les erreurs
3. Ajouter plus de données si nécessaire
4. Ré-entraîner

---

## 🛠️ Outils d'annotation

### Label Studio (Recommandé)
- Interface web intuitive
- Support YOLO
- Active Learning possible
- **URL** : https://labelstud.io/

### Alternatives
- **CVAT** : https://cvat.org/
- **Roboflow** : https://roboflow.com/ (avec API)
- **VGG Image Annotator (VIA)** : https://www.robots.ox.ac.uk/~vgg/software/via/

---

## 📈 Métriques à surveiller

Pendant l'entraînement, surveillez :
- **mAP@0.5** : Devrait être > 0.80 pour de bonnes performances
- **Precision** : Taux de vrais positifs
- **Recall** : Taux d'éléments détectés
- **F1-Score** : Équilibre précision/rappel

---

## ⚡ Astuces pour améliorer les performances

1. **Augmentation de données** :
   - Rotation, zoom, contraste
   - Déjà intégré dans YOLO

2. **Fine-tuning** :
   - Partir d'un modèle pré-entraîné (transfer learning)
   - Plus rapide que partir de zéro

3. **Hyperparamètres** :
   - Ajuster learning rate
   - Tester différentes tailles d'images (640, 1280)

4. **Données équilibrées** :
   - S'assurer d'avoir assez d'exemples pour chaque classe
   - Éviter le déséquilibre (ex: 1000 murs, 10 portes)

---

## 🔍 Vérification rapide

Pour vérifier que votre modèle fonctionne :

```python
from src.models.yolo_detector import YOLODetector
import numpy as np
from PIL import Image

# Charger votre modèle
detector = YOLODetector(
    model_path="models/detection/weights/best.pt",
    confidence=0.25
)

# Tester sur une image
image = np.array(Image.open("data/dataset/test/images/img001.jpg"))
detections = detector.detect(image)

print(f"{len(detections)} détections trouvées")
for det in detections:
    print(f"  - {det['class_name']}: {det['confidence']:.2f}")
```

---

## 📚 Ressources

- **YOLO Documentation** : https://docs.ultralytics.com
- **Label Studio Guide** : https://labelstud.io/guide
- **YOLO Training Tutorial** : Rechercher "YOLO custom training" sur YouTube
- **Dataset COCO** : Pour comprendre les classes par défaut

---

## ⚠️ Note importante

**Sans modèle personnalisé, vous aurez toujours 0 détections** sur des plans architecturaux. C'est normal et attendu. L'entraînement d'un modèle est une étape nécessaire pour ce projet.

---

## 🎯 Prochaines étapes

1. ✅ Comprendre pourquoi 0 détections (ce document)
2. 📝 Collecter des données (PDF de plans)
3. 🏷️ Annoter avec Label Studio
4. 🎯 Entraîner le modèle
5. ✅ Tester et améliorer

