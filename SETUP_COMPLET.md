# 📋 Checklist de Setup Complet

## Phase 1: Installation de base ✅

- [ ] Python 3.10+ installé
- [ ] Environnement virtuel créé et activé
- [ ] Dépendances installées (`pip install -r requirements.txt`)
- [ ] Fichier `.env` créé (copié depuis `.env.example`)
- [ ] Structure de répertoires créée

## Phase 2: Configuration des API (Optionnel) 🔑

### LLM (pour génération de données)
- [ ] Clé Anthropic API obtenue (https://console.anthropic.com)
- [ ] OU Clé OpenAI API obtenue (https://platform.openai.com)
- [ ] Clé ajoutée dans `.env`

### Snowflake (pour stockage)
- [ ] Compte Snowflake créé (https://signup.snowflake.com)
- [ ] Credentials ajoutés dans `.env`
- [ ] Tables créées (`python scripts/setup_snowflake.py`)

### Label Studio (pour annotation)
- [ ] Label Studio installé (via Docker ou pip)
- [ ] URL configurée dans `.env` (par défaut: http://localhost:8080)

## Phase 3: Test de base 🧪

- [ ] Streamlit fonctionne (`streamlit run frontend/streamlit_app.py`)
- [ ] Test d'extraction PDF réussi
- [ ] Test de détection YOLO réussi (avec modèle pré-entraîné)

## Phase 4: Préparation des données 📊

### Option A: Données réelles
- [ ] PDF collectés dans `data/raw/`
- [ ] Images extraites dans `data/processed/`
- [ ] Images annotées (manuellement ou automatiquement)

### Option B: Données synthétiques
- [ ] Scénarios générés via LLM
- [ ] Images synthétiques créées
- [ ] Données validées

### Format YOLO
- [ ] Dataset organisé (train/val/test)
- [ ] Fichier `data.yaml` configuré
- [ ] Labels au format YOLO

## Phase 5: Entraînement 🎯

- [ ] Modèle de base choisi (YOLO11n, YOLO11s, etc.)
- [ ] Hyperparamètres configurés
- [ ] Entraînement lancé
- [ ] Métriques évaluées
- [ ] Modèle sauvegardé

## Phase 6: Déploiement 🚀

### Docker (optionnel)
- [ ] Docker installé
- [ ] Docker Compose configuré
- [ ] Services lancés (YOLO server, Label Studio)

### Production
- [ ] API FastAPI testée
- [ ] Interface Streamlit déployée
- [ ] Monitoring configuré

## Phase 7: Documentation 📚

- [ ] README.md à jour
- [ ] Guide d'utilisation complété
- [ ] Exemples de code documentés
- [ ] Architecture documentée

## Vérification finale ✅

- [ ] Tous les modules importent sans erreur
- [ ] Tests unitaires passent (si disponibles)
- [ ] Pipeline complet fonctionne (PDF → DXF)
- [ ] Interface utilisateur opérationnelle

## Commandes de vérification

```bash
# Vérifier l'installation
python -c "import torch; import ultralytics; print('OK')"

# Tester les imports
python -c "from src.data.pdf_processor import PDFProcessor; print('OK')"

# Vérifier la configuration
python -c "from src.utils.config import validate_config; validate_config()"

# Tester Streamlit
streamlit run frontend/streamlit_app.py
```

## Problèmes courants et solutions

### 1. Erreur CUDA
**Solution**: Utiliser CPU ou installer CUDA toolkit

### 2. Erreur de mémoire
**Solution**: Réduire batch size, utiliser modèle plus petit

### 3. PDF non lisible
**Solution**: Vérifier que le PDF n'est pas protégé, essayer un autre PDF

### 4. Modèle YOLO non trouvé
**Solution**: Le script téléchargera automatiquement un modèle pré-entraîné

### 5. Erreur Snowflake
**Solution**: Vérifier les credentials, tester la connexion

## Support

Si vous rencontrez des problèmes:
1. Vérifier les logs dans `logs/app.log`
2. Consulter la documentation dans `docs/`
3. Vérifier les issues GitHub (si applicable)
4. Tester avec des données minimales d'abord

## Prochaines améliorations

- [ ] Support format BIM (IFC)
- [ ] Reconnaissance de texte (dimensions)
- [ ] Support 3D
- [ ] Intégration Revit/AutoCAD
- [ ] API publique
- [ ] Interface web complète

