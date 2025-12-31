# 📤 Sorties de l'Extraction PDF

## Vue d'ensemble

Lorsque vous lancez l'extraction d'un PDF dans l'interface Streamlit, voici ce que vous obtenez selon les options sélectionnées :

## 🖼️ Option 1 : "Extraire les images" (coché par défaut)

### Sortie :
- **Images PNG** de chaque page du PDF
- **Emplacement** : `temp/extracted/page_001.png`, `page_002.png`, etc.
- **Résolution** : 300 DPI (par défaut)
- **Format** : Images PNG haute qualité

### Affichage dans Streamlit :
- ✅ Message de succès : "X pages extraites"
- 📄 Affichage de chaque page extraite avec son numéro

---

## 🎨 Option 2 : "Prétraiter les images" (coché par défaut)

### Sortie :
- **Images améliorées** avec :
  - Dénuiser (réduction du bruit)
  - Amélioration du contraste (CLAHE)
  - Optimisation pour la détection

### Affichage dans Streamlit :
- 📸 Images prétraitées affichées à la place des images brutes

---

## 🔍 Option 3 : "Détecter les éléments" (coché par défaut)

### Sortie :
- **Détections YOLO** avec :
  - Bounding boxes (rectangles de détection)
  - Labels des éléments (wall, door, window, etc.)
  - Scores de confiance (0.0 à 1.0)

### Affichage dans Streamlit :
- ✅ Message : "**X éléments détectés**"
- 🖼️ **Image annotée** avec :
  - Rectangles rouges autour des éléments détectés
  - Labels avec scores de confiance
  - Exemple : `door (0.85)`, `window (0.92)`

### Format des détections :
```python
[
    {
        "bbox": [x1, y1, x2, y2],  # Coordonnées de la bounding box
        "confidence": 0.85,          # Score de confiance
        "class": 1,                 # ID de la classe
        "class_name": "door"        # Nom de la classe
    },
    ...
]
```

### Éléments détectables :
- 🧱 **wall** (mur)
- 🚪 **door** (porte)
- 🪟 **window** (fenêtre)
- 🏛️ **column** (colonne)
- 📐 **stairs** (escalier)

---

## 📐 Option 4 : "Exporter en CAD" (décoché par défaut)

### Sortie :
- **Fichiers DXF** pour chaque page
- **Format** : DXF R2010 (compatible AutoCAD, LibreCAD, etc.)

### Contenu du fichier DXF :
- **Couches (Layers)** :
  - `WALLS` (noir) : Murs
  - `DOORS` (marron) : Portes
  - `WINDOWS` (cyan) : Fenêtres
  - `COLUMNS` (gris) : Colonnes
  - `STAIRS` (orange) : Escaliers

### Affichage dans Streamlit :
- 📥 **Bouton de téléchargement** pour chaque page :
  - "Télécharger DXF - Page 1"
  - "Télécharger DXF - Page 2"
  - etc.

### Utilisation des fichiers DXF :
- Ouvrir avec **AutoCAD**, **LibreCAD**, **QCAD**, etc.
- Éditer les éléments vectoriels
- Utiliser dans des logiciels BIM

---

## 📊 Résumé des Sorties selon les Options

| Option | Sortie | Emplacement | Format |
|--------|--------|-------------|--------|
| ✅ Extraire les images | Images PNG | `temp/extracted/` | PNG |
| ✅ Prétraiter | Images améliorées | Affichage Streamlit | PNG |
| ✅ Détecter les éléments | Détections + Visualisation | Affichage Streamlit | Image annotée |
| ✅ Exporter en CAD | Fichiers DXF | Téléchargement | DXF |

---

## 📁 Structure des Fichiers Générés

```
temp/
└── extracted/
    ├── page_001.png    # Image de la page 1
    ├── page_002.png    # Image de la page 2
    └── ...

# Si export CAD activé :
temp/
└── output_page_1.dxf   # Fichier DXF page 1
└── output_page_2.dxf   # Fichier DXF page 2
```

---

## 🎯 Exemple de Sortie Complète

### Avec toutes les options cochées :

1. **Images extraites** :
   - ✅ "3 pages extraites"
   - 📄 Affichage de chaque page

2. **Détections** :
   - ✅ "**15 éléments détectés**"
   - 🖼️ Image avec rectangles rouges et labels

3. **Export CAD** :
   - 📥 Bouton "Télécharger DXF - Page 1"
   - 📥 Bouton "Télécharger DXF - Page 2"
   - 📥 Bouton "Télécharger DXF - Page 3"

### Exemple visuel dans Streamlit :

```
✅ 3 pages extraites

Page 1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
**15 éléments détectés**

[Image avec rectangles rouges et labels]
door (0.85)  window (0.92)  wall (0.78) ...

[📥 Télécharger DXF - Page 1]

Page 2
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
**12 éléments détectés**

[Image avec détections]

[📥 Télécharger DXF - Page 2]
```

---

## 💡 Conseils

### Pour une extraction basique :
- ✅ Extraire les images
- ✅ Prétraiter les images
- ❌ Détecter les éléments (si pas de modèle entraîné)
- ❌ Exporter en CAD

### Pour une extraction complète :
- ✅ Toutes les options cochées
- Nécessite un modèle YOLO entraîné pour de bonnes détections

### Pour tester sans modèle :
- ✅ Extraire les images
- ✅ Prétraiter les images
- ❌ Détecter les éléments (utilisera modèle pré-entraîné générique)
- ✅ Exporter en CAD (si vous voulez tester l'export)

---

## ⚠️ Notes Importantes

1. **Modèle YOLO** : 
   - Si vous n'avez pas de modèle personnalisé, le système utilisera un modèle pré-entraîné générique
   - Les détections peuvent être moins précises sur des plans architecturaux spécifiques
   - Pour de meilleures performances, entraînez un modèle sur vos données

2. **Fichiers temporaires** :
   - Les fichiers dans `temp/` sont temporaires
   - Sauvegardez les fichiers DXF si vous voulez les conserver

3. **Qualité des détections** :
   - Dépend de la qualité du PDF source
   - Dépend du modèle YOLO utilisé
   - Ajustez les seuils de confiance dans la sidebar si nécessaire

---

## 🔄 Prochaines Étapes après l'Extraction

1. **Examiner les détections** : Vérifier la précision
2. **Télécharger les DXF** : Si export activé
3. **Corriger les annotations** : Si nécessaire, utiliser Label Studio
4. **Entraîner un modèle** : Pour améliorer les détections futures
5. **Réutiliser les images** : Pour annotation ou entraînement

