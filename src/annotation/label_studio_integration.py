"""Intégration avec Label Studio"""

from typing import List, Dict, Optional
from pathlib import Path
import requests
from loguru import logger
from src.utils.config import LABEL_STUDIO_URL, LABEL_STUDIO_API_KEY


class LabelStudioIntegration:
    """Intégration avec Label Studio pour annotation"""
    
    def __init__(self, url: Optional[str] = None, api_key: Optional[str] = None):
        """
        Args:
            url: URL de Label Studio
            api_key: Clé API Label Studio
        """
        self.url = url or LABEL_STUDIO_URL
        self.api_key = api_key or LABEL_STUDIO_API_KEY
        self.headers = {
            "Authorization": f"Token {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def create_project(self, title: str, description: str = "") -> Dict:
        """
        Crée un nouveau projet Label Studio
        
        Args:
            title: Titre du projet
            description: Description
            
        Returns:
            Informations du projet créé
        """
        url = f"{self.url}/api/projects"
        
        data = {
            "title": title,
            "description": description,
            "label_config": self._get_label_config()
        }
        
        try:
            response = requests.post(url, json=data, headers=self.headers)
            response.raise_for_status()
            project = response.json()
            logger.info(f"Projet créé: {project['id']}")
            return project
        except Exception as e:
            logger.error(f"Erreur lors de la création du projet: {e}")
            raise
    
    def import_tasks(self, project_id: int, tasks: List[Dict]) -> Dict:
        """
        Importe des tâches dans un projet
        
        Args:
            project_id: ID du projet
            tasks: Liste de tâches à importer
            
        Returns:
            Résultat de l'import
        """
        url = f"{self.url}/api/projects/{project_id}/import"
        
        try:
            response = requests.post(url, json=tasks, headers=self.headers)
            response.raise_for_status()
            result = response.json()
            logger.info(f"{len(tasks)} tâches importées")
            return result
        except Exception as e:
            logger.error(f"Erreur lors de l'import: {e}")
            raise
    
    def export_annotations(self, project_id: int, format: str = "JSON") -> List[Dict]:
        """
        Exporte les annotations d'un projet
        
        Args:
            project_id: ID du projet
            format: Format d'export (JSON, COCO, YOLO, etc.)
            
        Returns:
            Liste d'annotations
        """
        url = f"{self.url}/api/projects/{project_id}/export"
        params = {"exportType": format}
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            annotations = response.json()
            logger.info(f"{len(annotations)} annotations exportées")
            return annotations
        except Exception as e:
            logger.error(f"Erreur lors de l'export: {e}")
            raise
    
    def _get_label_config(self) -> str:
        """Retourne la configuration de labels pour plans architecturaux"""
        return """
<View>
  <Image name="image" value="$image"/>
  <RectangleLabels name="label" toName="image">
    <Label value="wall" background="black"/>
    <Label value="door" background="brown"/>
    <Label value="window" background="lightblue"/>
    <Label value="column" background="gray"/>
    <Label value="stairs" background="orange"/>
  </RectangleLabels>
</View>
"""

