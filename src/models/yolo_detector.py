"""Détecteur YOLO pour éléments architecturaux"""

from pathlib import Path
from typing import List, Dict, Tuple, Optional
import numpy as np
from ultralytics import YOLO
from loguru import logger
from src.utils.config import YOLO_CONFIG


class YOLODetector:
    """Détecteur d'objets basé sur YOLO v11"""
    
    def __init__(
        self,
        model_path: Optional[str] = None,
        task: str = "detect",  # detect, segment, pose
        confidence: float = 0.25,
        iou: float = 0.45
    ):
        """
        Args:
            model_path: Chemin vers le modèle YOLO (.pt)
            task: Type de tâche (detect, segment, pose)
            confidence: Seuil de confiance
            iou: Seuil IoU pour NMS
        """
        self.task = task
        self.confidence = confidence or YOLO_CONFIG["confidence_threshold"]
        self.iou = iou or YOLO_CONFIG["iou_threshold"]
        
        # Charger le modèle
        if model_path:
            self.model_path = Path(model_path)
        else:
            self.model_path = Path(YOLO_CONFIG["model_path"])
        
        if self.model_path.exists():
            logger.info(f"Chargement du modèle: {self.model_path}")
            self.model = YOLO(str(self.model_path))
        else:
            logger.warning(f"Modèle non trouvé: {self.model_path}, utilisation du modèle pré-entraîné")
            # Utiliser un modèle pré-entraîné comme base
            if task == "detect":
                self.model = YOLO("yolo11n.pt")  # nano pour début
            elif task == "segment":
                self.model = YOLO("yolo11n-seg.pt")
            elif task == "pose":
                self.model = YOLO("yolo11n-pose.pt")
            else:
                self.model = YOLO("yolo11n.pt")
    
    def detect(self, image: np.ndarray) -> List[Dict]:
        """
        Détecte les éléments architecturaux dans une image
        
        Args:
            image: Image numpy array (RGB)
            
        Returns:
            Liste de détections avec bbox, confidence, class
        """
        logger.debug("Début de la détection")
        
        # Exécuter l'inférence
        results = self.model(
            image,
            conf=self.confidence,
            iou=self.iou,
            verbose=False
        )
        
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    # Coordonnées de la bounding box
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    
                    # Classe et confiance
                    cls = int(box.cls[0].cpu().numpy())
                    conf = float(box.conf[0].cpu().numpy())
                    
                    # Nom de la classe
                    class_name = self.model.names[cls] if hasattr(self.model, 'names') else f"class_{cls}"
                    
                    detections.append({
                        "bbox": [float(x1), float(y1), float(x2), float(y2)],
                        "confidence": conf,
                        "class": cls,
                        "class_name": class_name,
                    })
        
        logger.debug(f"{len(detections)} détections trouvées")
        return detections
    
    def segment(self, image: np.ndarray) -> List[Dict]:
        """
        Segmentation d'éléments architecturaux
        
        Args:
            image: Image numpy array (RGB)
            
        Returns:
            Liste de segments avec masques
        """
        logger.debug("Début de la segmentation")
        
        results = self.model(
            image,
            conf=self.confidence,
            iou=self.iou,
            verbose=False
        )
        
        segments = []
        for result in results:
            if result.masks is not None:
                boxes = result.boxes
                masks = result.masks
                
                for i, (box, mask) in enumerate(zip(boxes, masks.data)):
                    # Bounding box
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    cls = int(box.cls[0].cpu().numpy())
                    conf = float(box.conf[0].cpu().numpy())
                    
                    # Masque de segmentation
                    mask_array = mask.cpu().numpy()
                    
                    segments.append({
                        "bbox": [float(x1), float(y1), float(x2), float(y2)],
                        "mask": mask_array.tolist(),
                        "confidence": conf,
                        "class": cls,
                        "class_name": self.model.names[cls] if hasattr(self.model, 'names') else f"class_{cls}",
                    })
        
        logger.debug(f"{len(segments)} segments trouvés")
        return segments
    
    def detect_keypoints(self, image: np.ndarray) -> List[Dict]:
        """
        Détection de keypoints (points clés) pour éléments architecturaux
        
        Args:
            image: Image numpy array (RGB)
            
        Returns:
            Liste de détections avec keypoints
        """
        logger.debug("Début de la détection de keypoints")
        
        results = self.model(
            image,
            conf=self.confidence,
            iou=self.iou,
            verbose=False
        )
        
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is not None and result.keypoints is not None:
                for box, keypoints in zip(boxes, result.keypoints.data):
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    cls = int(box.cls[0].cpu().numpy())
                    conf = float(box.conf[0].cpu().numpy())
                    
                    # Keypoints
                    kpts = keypoints.cpu().numpy()
                    kpts_list = []
                    for kpt in kpts:
                        kpts_list.append({
                            "x": float(kpt[0]),
                            "y": float(kpt[1]),
                            "confidence": float(kpt[2]) if len(kpt) > 2 else 1.0
                        })
                    
                    detections.append({
                        "bbox": [float(x1), float(y1), float(x2), float(y2)],
                        "keypoints": kpts_list,
                        "confidence": conf,
                        "class": cls,
                        "class_name": self.model.names[cls] if hasattr(self.model, 'names') else f"class_{cls}",
                    })
        
        logger.debug(f"{len(detections)} détections avec keypoints trouvées")
        return detections
    
    def train(
        self,
        data_yaml: str,
        epochs: int = 100,
        imgsz: int = 640,
        batch: int = 16,
        device: str = "cuda"
    ) -> Path:
        """
        Entraîne le modèle YOLO
        
        Args:
            data_yaml: Chemin vers le fichier YAML de configuration des données
            epochs: Nombre d'époques
            imgsz: Taille des images
            batch: Taille du batch
            device: Device (cuda, cpu, mps)
            
        Returns:
            Chemin vers le meilleur modèle
        """
        logger.info(f"Début de l'entraînement: {epochs} époques")
        
        results = self.model.train(
            data=data_yaml,
            epochs=epochs,
            imgsz=imgsz,
            batch=batch,
            device=device,
            project="models",
            name=self.task,
        )
        
        best_model = Path(results.save_dir) / "weights" / "best.pt"
        logger.info(f"Entraînement terminé. Meilleur modèle: {best_model}")
        
        return best_model

