# Installation de Poppler (Optionnel)

## ⚠️ Note Importante

**Poppler n'est plus obligatoire !** Le projet utilise maintenant **PyMuPDF** par défaut, qui ne nécessite aucune installation supplémentaire.

Si `pdf2image` n'est pas disponible ou si Poppler n'est pas installé, le système basculera automatiquement vers PyMuPDF.

## Pourquoi installer Poppler ?

Poppler (via `pdf2image`) peut offrir une meilleure qualité d'extraction dans certains cas, mais PyMuPDF fonctionne très bien pour la plupart des usages.

## Installation sur Windows

### Option 1: Installation manuelle (Recommandé)

1. **Télécharger Poppler pour Windows** :
   - Aller sur : https://github.com/oschwartz10612/poppler-windows/releases/
   - Télécharger la dernière version (ex: `Release-23.11.0-0.zip`)

2. **Extraire l'archive** :
   - Extraire dans un dossier, par exemple : `C:\poppler`
   - Vous devriez avoir : `C:\poppler\Library\bin\`

3. **Ajouter au PATH** :
   - Ouvrir "Variables d'environnement" (rechercher dans le menu Démarrer)
   - Cliquer sur "Variables d'environnement"
   - Dans "Variables système", trouver "Path" et cliquer "Modifier"
   - Cliquer "Nouveau" et ajouter : `C:\poppler\Library\bin`
   - Cliquer "OK" sur toutes les fenêtres

4. **Redémarrer le terminal/IDE** :
   - Fermer et rouvrir votre terminal ou IDE pour que les changements prennent effet

5. **Vérifier l'installation** :
   ```bash
   pdftoppm -h
   ```
   Si cela affiche l'aide, Poppler est installé correctement.

### Option 2: Via Chocolatey (si installé)

```bash
choco install poppler
```

### Option 3: Via Conda (si vous utilisez Conda)

```bash
conda install -c conda-forge poppler
```

## Installation sur Linux

### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install poppler-utils
```

### Fedora
```bash
sudo dnf install poppler-utils
```

### Arch Linux
```bash
sudo pacman -S poppler
```

## Installation sur macOS

### Via Homebrew
```bash
brew install poppler
```

## Vérification

Pour vérifier que Poppler est installé et accessible :

```python
from pdf2image import convert_from_path
import os

# Vérifier si pdf2image peut trouver Poppler
try:
    # Tester avec un PDF de test
    images = convert_from_path("test.pdf", dpi=150)
    print("✅ Poppler fonctionne correctement")
except Exception as e:
    print(f"❌ Erreur: {e}")
```

## Dépannage

### Erreur: "Unable to get page count. Is poppler installed and in PATH?"

**Solutions** :

1. **Vérifier que Poppler est dans le PATH** :
   ```bash
   # Windows (PowerShell)
   $env:Path -split ';' | Select-String poppler
   
   # Linux/Mac
   which pdftoppm
   ```

2. **Spécifier le chemin manuellement** (si nécessaire) :
   ```python
   from pdf2image import convert_from_path
   
   # Windows
   images = convert_from_path(
       "file.pdf",
       poppler_path=r"C:\poppler\Library\bin"
   )
   
   # Linux/Mac
   images = convert_from_path(
       "file.pdf",
       poppler_path="/usr/bin"
   )
   ```

3. **Utiliser PyMuPDF à la place** (recommandé) :
   - Le projet utilise automatiquement PyMuPDF si pdf2image échoue
   - Aucune action nécessaire, cela fonctionne automatiquement

## Alternative : Utiliser PyMuPDF uniquement

Si vous ne souhaitez pas installer Poppler, le projet fonctionne parfaitement avec PyMuPDF seul. Le code détecte automatiquement si `pdf2image` est disponible et bascule vers PyMuPDF si nécessaire.

**Avantages de PyMuPDF** :
- ✅ Aucune installation supplémentaire
- ✅ Fonctionne immédiatement
- ✅ Bonne qualité d'extraction
- ✅ Plus rapide dans certains cas

**Avantages de pdf2image (avec Poppler)** :
- ✅ Parfois meilleure qualité pour PDF complexes
- ✅ Plus d'options de configuration

## Recommandation

**Pour la plupart des utilisateurs** : Utilisez PyMuPDF (par défaut). C'est plus simple et fonctionne très bien.

**Si vous avez des problèmes de qualité** : Installez Poppler et utilisez pdf2image.

