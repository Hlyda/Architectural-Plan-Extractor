"""Génération de données synthétiques via LLM"""

import json
from typing import List, Dict, Any, Optional
from pathlib import Path
import anthropic
from openai import OpenAI
from loguru import logger
from src.utils.config import ANTHROPIC_API_KEY, OPENAI_API_KEY


class SyntheticDataGenerator:
    """Générateur de données synthétiques pour plans architecturaux"""
    
    def __init__(self, llm_provider: str = "anthropic"):
        """
        Args:
            llm_provider: "anthropic" ou "openai"
        """
        self.provider = llm_provider
        
        if llm_provider == "anthropic":
            if not ANTHROPIC_API_KEY:
                raise ValueError(
                    "Clé API Anthropic non configurée. "
                    "Veuillez ajouter ANTHROPIC_API_KEY dans le fichier .env"
                )
            self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        elif llm_provider == "openai":
            if not OPENAI_API_KEY:
                raise ValueError(
                    "Clé API OpenAI non configurée. "
                    "Veuillez ajouter OPENAI_API_KEY dans le fichier .env"
                )
            self.client = OpenAI(api_key=OPENAI_API_KEY)
        else:
            raise ValueError(f"Provider LLM non supporté: {llm_provider}. Utilisez 'anthropic' ou 'openai'")
    
    def generate_scenarios(
        self,
        count: int,
        reference_plans: Optional[List[Dict]] = None,
        output_path: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Génère des scénarios de plans architecturaux via LLM
        
        Args:
            count: Nombre de scénarios à générer
            reference_plans: Plans de référence pour inspiration (optionnel)
            output_path: Chemin pour sauvegarder les scénarios JSON
            
        Returns:
            Liste de scénarios en format JSON
        """
        logger.info(f"Génération de {count} scénarios de plans architecturaux")
        
        prompt = self._build_prompt(count, reference_plans)
        
        try:
            if self.provider == "anthropic":
                response = self.client.messages.create(
                    model="claude-3-5-sonnet-20240620",  # Modèle valide Anthropic
                    max_tokens=16000,
                    messages=[{"role": "user", "content": prompt}]
                )
                content = response.content[0].text
            else:  # OpenAI
                response = self.client.chat.completions.create(
                    model="gpt-4o",  # Modèle OpenAI plus récent et stable
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=16000
                )
                content = response.choices[0].message.content
            
            # Parser le JSON de la réponse
            scenarios = self._parse_scenarios(content)
            
            # Sauvegarder si chemin spécifié
            if output_path:
                output_path = Path(output_path)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(scenarios, f, indent=2, ensure_ascii=False)
                logger.info(f"Scénarios sauvegardés: {output_path}")
            
            logger.info(f"{len(scenarios)} scénarios générés")
            return scenarios
            
        except anthropic.APIError as e:
            error_msg = f"Erreur API Anthropic: {e}"
            logger.error(error_msg)
            raise ValueError(error_msg) from e
        except Exception as e:
            error_msg = f"Erreur lors de la génération: {e}"
            logger.error(error_msg)
            raise ValueError(error_msg) from e
    
    def _build_prompt(self, count: int, reference_plans: Optional[List[Dict]]) -> str:
        """Construit le prompt pour le LLM"""
        
        base_prompt = f"""Tu es un expert en architecture. Génère {count} scénarios variés de plans architecturaux au format JSON.

Chaque scénario doit contenir:
- dimensions: {{"width": float, "height": float}} (en mètres)
- rooms: liste de pièces avec {{"name": str, "type": str, "x": float, "y": float, "width": float, "height": float}}
- walls: liste de murs avec {{"x1": float, "y1": float, "x2": float, "y2": float, "thickness": float, "type": "interior"|"exterior"}}
- doors: liste de portes avec {{"x": float, "y": float, "width": float, "height": float, "type": "single"|"double"|"sliding", "rotation": float}}
- windows: liste de fenêtres avec {{"x": float, "y": float, "width": float, "height": float, "type": "fixed"|"sliding"|"casement", "rotation": float}}
- columns: liste de colonnes avec {{"x": float, "y": float, "diameter": float}}
- stairs: liste d'escaliers avec {{"x": float, "y": float, "width": float, "height": float, "direction": "up"|"down"}}

Variations à inclure:
- Différentes tailles de bâtiments (appartements, maisons, bureaux)
- Différentes configurations de pièces
- Différents styles architecturaux
- Différentes orientations et rotations

Retourne UNIQUEMENT un JSON valide avec un tableau de scénarios:
[
  {{
    "scenario_id": 1,
    "dimensions": {{...}},
    "rooms": [...],
    "walls": [...],
    "doors": [...],
    "windows": [...],
    "columns": [...],
    "stairs": [...]
  }},
  ...
]
"""
        
        if reference_plans:
            ref_text = "\n\nPlans de référence:\n" + json.dumps(reference_plans[:5], indent=2)
            base_prompt += ref_text
        
        return base_prompt
    
    def _parse_scenarios(self, content: str) -> List[Dict[str, Any]]:
        """Parse les scénarios depuis la réponse LLM"""
        # Extraire le JSON de la réponse (peut contenir du markdown)
        content = content.strip()
        
        # Retirer les blocs de code markdown si présents
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:-1]) if lines[-1].startswith("```") else "\n".join(lines[1:])
        
        try:
            scenarios = json.loads(content)
            if isinstance(scenarios, list):
                return scenarios
            elif isinstance(scenarios, dict) and "scenarios" in scenarios:
                return scenarios["scenarios"]
            else:
                return [scenarios]
        except json.JSONDecodeError as e:
            logger.error(f"Erreur de parsing JSON: {e}")
            logger.debug(f"Contenu reçu: {content[:500]}")
            raise
    
    def generate_image_from_scenario(
        self,
        scenario: Dict[str, Any],
        output_path: str,
        scale: float = 100.0  # pixels par mètre
    ) -> str:
        """
        Génère une image de plan à partir d'un scénario JSON
        
        Note: Cette fonction nécessite une bibliothèque de rendu graphique
        ou peut être intégrée avec un générateur d'images IA
        
        Args:
            scenario: Scénario JSON
            output_path: Chemin de sortie
            scale: Échelle de conversion mètres -> pixels
            
        Returns:
            Chemin de l'image générée
        """
        from PIL import Image, ImageDraw
        
        # Calculer les dimensions de l'image
        dims = scenario.get("dimensions", {"width": 10, "height": 10})
        img_width = int(dims["width"] * scale)
        img_height = int(dims["height"] * scale)
        
        # Créer l'image
        img = Image.new("RGB", (img_width, img_height), color="white")
        draw = ImageDraw.Draw(img)
        
        # Dessiner les murs
        for wall in scenario.get("walls", []):
            x1 = int(wall["x1"] * scale)
            y1 = int(wall["y1"] * scale)
            x2 = int(wall["x2"] * scale)
            y2 = int(wall["y2"] * scale)
            thickness = int(wall.get("thickness", 0.2) * scale)
            
            # Dessiner un rectangle pour le mur
            draw.rectangle(
                [(x1, y1), (x2, y2)],
                fill="black",
                outline="black",
                width=thickness
            )
        
        # Dessiner les portes
        for door in scenario.get("doors", []):
            x = int(door["x"] * scale)
            y = int(door["y"] * scale)
            width = int(door["width"] * scale)
            height = int(door["height"] * scale)
            
            draw.rectangle(
                [(x, y), (x + width, y + height)],
                fill="brown",
                outline="black"
            )
        
        # Dessiner les fenêtres
        for window in scenario.get("windows", []):
            x = int(window["x"] * scale)
            y = int(window["y"] * scale)
            width = int(window["width"] * scale)
            height = int(window["height"] * scale)
            
            draw.rectangle(
                [(x, y), (x + width, y + height)],
                fill="lightblue",
                outline="black"
            )
        
        # Sauvegarder
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(output_path)
        
        logger.info(f"Image générée: {output_path}")
        return str(output_path)

