# Configuration des Modèles LLM

## Modèles Anthropic (Claude)

### Modèles disponibles

Le projet utilise actuellement **Claude 3.5 Sonnet** qui est le modèle le plus performant :

- **`claude-3-5-sonnet-20240620`** ✅ (modèle actuel)
  - Modèle recommandé
  - Excellent pour la génération de JSON structuré
  - Bon équilibre performance/coût

### Autres modèles Anthropic disponibles

Si vous souhaitez utiliser d'autres modèles, modifiez `src/data/data_generator.py` :

- `claude-3-opus-20240229` : Plus puissant mais plus cher
- `claude-3-sonnet-20240229` : Version précédente
- `claude-3-haiku-20240307` : Plus rapide et moins cher, moins performant

### Configuration

1. Obtenir une clé API Anthropic :
   - Aller sur https://console.anthropic.com
   - Créer un compte ou se connecter
   - Générer une clé API

2. Ajouter dans `.env` :
```env
ANTHROPIC_API_KEY=sk-ant-api03-...
```

## Modèles OpenAI (GPT)

### Modèles disponibles

Le projet utilise actuellement **GPT-4o** :

- **`gpt-4o`** ✅ (modèle actuel)
  - Modèle le plus récent et performant
  - Excellent pour la génération structurée

### Autres modèles OpenAI disponibles

- `gpt-4-turbo` : Version précédente
- `gpt-4` : Modèle standard
- `gpt-3.5-turbo` : Plus économique mais moins performant

### Configuration

1. Obtenir une clé API OpenAI :
   - Aller sur https://platform.openai.com
   - Créer un compte ou se connecter
   - Générer une clé API

2. Ajouter dans `.env` :
```env
OPENAI_API_KEY=sk-...
```

## Changer de modèle

Pour utiliser un autre modèle, modifiez `src/data/data_generator.py` :

```python
# Pour Anthropic
response = self.client.messages.create(
    model="claude-3-5-sonnet-20240620",  # Changer ici
    max_tokens=16000,
    messages=[{"role": "user", "content": prompt}]
)

# Pour OpenAI
response = self.client.chat.completions.create(
    model="gpt-4o",  # Changer ici
    messages=[{"role": "user", "content": prompt}],
    max_tokens=16000
)
```

## Dépannage

### Erreur 404 - Model not found

**Cause** : Le modèle spécifié n'existe pas ou n'est plus disponible.

**Solution** : 
- Vérifier la liste des modèles disponibles sur le site du fournisseur
- Utiliser un modèle valide (voir listes ci-dessus)
- Vérifier la date du modèle (format YYYYMMDD)

### Erreur 401 - Unauthorized

**Cause** : Clé API invalide ou manquante.

**Solution** :
- Vérifier que la clé API est correcte dans `.env`
- Vérifier que la clé n'a pas expiré
- Régénérer une nouvelle clé si nécessaire

### Erreur Rate Limit

**Cause** : Trop de requêtes en peu de temps.

**Solution** :
- Attendre quelques minutes
- Réduire le nombre de scénarios générés
- Vérifier votre plan d'abonnement

## Coûts approximatifs

### Anthropic Claude 3.5 Sonnet
- Input : ~$3/million tokens
- Output : ~$15/million tokens

### OpenAI GPT-4o
- Input : ~$2.50/million tokens
- Output : ~$10/million tokens

**Note** : Pour générer 100 scénarios, vous utiliserez environ 50,000-100,000 tokens.

## Recommandations

1. **Pour débuter** : Utilisez Claude 3.5 Sonnet (bon équilibre)
2. **Pour économiser** : Utilisez Claude 3 Haiku ou GPT-3.5-turbo
3. **Pour la qualité maximale** : Utilisez Claude 3 Opus ou GPT-4o

## Test de configuration

Pour tester si votre configuration fonctionne :

```python
from src.data.data_generator import SyntheticDataGenerator

# Tester Anthropic
try:
    generator = SyntheticDataGenerator(llm_provider="anthropic")
    scenarios = generator.generate_scenarios(count=1)
    print("✅ Anthropic configuré correctement")
except Exception as e:
    print(f"❌ Erreur Anthropic: {e}")

# Tester OpenAI
try:
    generator = SyntheticDataGenerator(llm_provider="openai")
    scenarios = generator.generate_scenarios(count=1)
    print("✅ OpenAI configuré correctement")
except Exception as e:
    print(f"❌ Erreur OpenAI: {e}")
```

