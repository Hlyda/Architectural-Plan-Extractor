"""Active Learning pour annotation automatique"""

from typing import List, Dict, Optional
import numpy as np
from pathlib import Path
from loguru import logger
from src.models.yolo_detector import YOLODetector


class ActiveLearning:
    """Système d'apprentissage actif pour améliorer les annotations"""
    
    def __init__(self, detector: Optional[YOLODetector] = None):
        """
        Args:
            detector: Détecteur YOLO (optionnel)
        """
        self.detector = detector or YOLODetector()
        self.uncertain_samples = []
    
    def predict_with_uncertainty(
        self,
        image: np.ndarray,
        uncertainty_threshold: float = 0.5
    ) -> Dict:
        """
        Prédit avec calcul d'incertitude
        
        Args:
            image: Image à analyser
            uncertainty_threshold: Seuil d'incertitude
            
        Returns:
            Dictionnaire avec prédictions et scores d'incertitude
        """
        detections = self.detector.detect(image)
        
        # Calculer l'incertitude (basé sur la confiance)
        uncertain_detections = []
        certain_detections = []
        
        for det in detections:
            confidence = det["confidence"]
            uncertainty = 1.0 - confidence
            
            det["uncertainty"] = uncertainty
            
            if uncertainty > uncertainty_threshold:
                uncertain_detections.append(det)
            else:
                certain_detections.append(det)
        
        return {
            "certain": certain_detections,
            "uncertain": uncertain_detections,
            "total": len(detections),
            "uncertainty_rate": len(uncertain_detections) / len(detections) if detections else 0.0
        }
    
    def suggest_annotations(
        self,
        image: np.ndarray,
        min_confidence: float = 0.3
    ) -> List[Dict]:
        """
        Suggère des annotations pour une image
        
        Args:
            image: Image à annoter
            min_confidence: Confiance minimale pour suggérer
            
        Returns:
            Liste d'annotations suggérées
        """
        detections = self.detector.detect(image)
        
        suggestions = []
        for det in detections:
            if det["confidence"] >= min_confidence:
                suggestions.append({
                    "bbox": det["bbox"],
                    "label": det["class_name"],
                    "confidence": det["confidence"],
                    "needs_review": det["confidence"] < 0.7,  # Flag pour révision
                })
        
        logger.info(f"{len(suggestions)} annotations suggérées")
        return suggestions
    
    def export_for_label_studio(
        self,
        image_path: str,
        suggestions: List[Dict],
        output_path: str
    ) -> str:
        """
        Exporte les suggestions au format Label Studio
        
        Args:
            image_path: Chemin vers l'image
            suggestions: Annotations suggérées
            output_path: Chemin de sortie JSON
            
        Returns:
            Chemin du fichier exporté
        """
        import json
        
        # Format Label Studio
        label_studio_data = {
            "data": {
                "image": f"/data/local-files/?d={image_path}"
            },
            "predictions": [{
                "model_version": "yolo_v11",
                "score": 0.95,
                "result": []
            }]
        }
        
        # Convertir les suggestions
        for sug in suggestions:
            bbox = sug["bbox"]
            x1, y1, x2, y2 = bbox
            
            label_studio_data["predictions"][0]["result"].append({
                "from_name": "label",
                "to_name": "image",
                "type": "rectanglelabels",
                "value": {
                    "x": x1,
                    "y": y1,
                    "width": x2 - x1,
                    "height": y2 - y1,
                    "rectanglelabels": [sug["label"]]
                },
                "score": sug["confidence"]
            })
        
        # Sauvegarder
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(label_studio_data, f, indent=2)
        
        logger.info(f"Export Label Studio: {output_path}")
        return str(output_path)

