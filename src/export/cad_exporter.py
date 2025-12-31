"""Export vers formats CAD (DWG, DXF)"""

from pathlib import Path
from typing import List, Dict, Optional
import ezdxf
from ezdxf import colors
from loguru import logger


class CADExporter:
    """Exporteur vers formats CAD"""
    
    def __init__(self):
        self.dxf_version = "R2010"
    
    def export_to_dxf(
        self,
        elements: Dict,
        output_path: str,
        scale: float = 1.0
    ) -> str:
        """
        Exporte les éléments vers un fichier DXF
        
        Args:
            elements: Dictionnaire avec walls, doors, windows, etc.
            output_path: Chemin de sortie
            scale: Échelle de conversion
            
        Returns:
            Chemin du fichier créé
        """
        logger.info(f"Export DXF vers {output_path}")
        
        # Créer un nouveau document DXF
        doc = ezdxf.new(self.dxf_version)
        msp = doc.modelspace()
        
        # Couches (layers)
        doc.layers.add("WALLS", color=colors.BLACK)
        doc.layers.add("DOORS", color=colors.BROWN)
        doc.layers.add("WINDOWS", color=colors.CYAN)
        doc.layers.add("COLUMNS", color=colors.GRAY)
        doc.layers.add("STAIRS", color=colors.ORANGE)
        
        # Dessiner les murs
        for wall in elements.get("walls", []):
            x1, y1 = wall["x1"] * scale, wall["y1"] * scale
            x2, y2 = wall["x2"] * scale, wall["y2"] * scale
            thickness = wall.get("thickness", 0.2) * scale
            
            msp.add_line(
                (x1, y1),
                (x2, y2),
                dxfattribs={"layer": "WALLS", "lineweight": int(thickness * 10)}
            )
        
        # Dessiner les portes
        for door in elements.get("doors", []):
            x, y = door["x"] * scale, door["y"] * scale
            width = door["width"] * scale
            height = door["height"] * scale
            
            # Rectangle pour la porte
            msp.add_lwpolyline(
                [
                    (x, y),
                    (x + width, y),
                    (x + width, y + height),
                    (x, y + height),
                    (x, y)
                ],
                dxfattribs={"layer": "DOORS"}
            )
        
        # Dessiner les fenêtres
        for window in elements.get("windows", []):
            x, y = window["x"] * scale, window["y"] * scale
            width = window["width"] * scale
            height = window["height"] * scale
            
            msp.add_lwpolyline(
                [
                    (x, y),
                    (x + width, y),
                    (x + width, y + height),
                    (x, y + height),
                    (x, y)
                ],
                dxfattribs={"layer": "WINDOWS"}
            )
        
        # Dessiner les colonnes
        for column in elements.get("columns", []):
            x, y = column["x"] * scale, column["y"] * scale
            radius = (column.get("diameter", 0.3) / 2) * scale
            
            msp.add_circle(
                (x, y),
                radius,
                dxfattribs={"layer": "COLUMNS"}
            )
        
        # Dessiner les escaliers
        for stair in elements.get("stairs", []):
            x, y = stair["x"] * scale, stair["y"] * scale
            width = stair["width"] * scale
            height = stair["height"] * scale
            
            msp.add_lwpolyline(
                [
                    (x, y),
                    (x + width, y),
                    (x + width, y + height),
                    (x, y + height),
                    (x, y)
                ],
                dxfattribs={"layer": "STAIRS"}
            )
        
        # Sauvegarder
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        doc.saveas(output_path)
        
        logger.info(f"Fichier DXF créé: {output_path}")
        return str(output_path)
    
    def export_to_json(
        self,
        elements: Dict,
        output_path: str,
        metadata: Optional[Dict] = None
    ) -> str:
        """
        Exporte vers JSON structuré
        
        Args:
            elements: Éléments architecturaux
            output_path: Chemin de sortie
            metadata: Métadonnées additionnelles
            
        Returns:
            Chemin du fichier créé
        """
        import json
        
        output_data = {
            "metadata": metadata or {},
            "elements": elements
        }
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Fichier JSON créé: {output_path}")
        return str(output_path)
    
    def convert_detections_to_elements(
        self,
        detections: List[Dict],
        image_shape: tuple,
        scale_factor: float = 0.01  # pixels -> mètres
    ) -> Dict:
        """
        Convertit les détections YOLO en éléments architecturaux
        
        Args:
            detections: Détections YOLO
            image_shape: (height, width) de l'image
            scale_factor: Facteur de conversion pixels -> mètres
            
        Returns:
            Dictionnaire d'éléments
        """
        elements = {
            "walls": [],
            "doors": [],
            "windows": [],
            "columns": [],
            "stairs": []
        }
        
        img_height, img_width = image_shape[:2]
        
        for det in detections:
            bbox = det["bbox"]
            class_name = det["class_name"].lower()
            
            x1, y1, x2, y2 = bbox
            
            # Convertir en coordonnées réelles (centrées)
            center_x = ((x1 + x2) / 2 - img_width / 2) * scale_factor
            center_y = ((y1 + y2) / 2 - img_height / 2) * scale_factor
            width = (x2 - x1) * scale_factor
            height = (y2 - y1) * scale_factor
            
            element = {
                "x": center_x,
                "y": center_y,
                "width": width,
                "height": height,
                "confidence": det["confidence"]
            }
            
            # Classer selon le type
            if "wall" in class_name or "mur" in class_name:
                elements["walls"].append({
                    "x1": x1 * scale_factor,
                    "y1": y1 * scale_factor,
                    "x2": x2 * scale_factor,
                    "y2": y2 * scale_factor,
                    "thickness": 0.2,
                    "type": "interior" if "interior" in class_name else "exterior"
                })
            elif "door" in class_name or "porte" in class_name:
                elements["doors"].append(element)
            elif "window" in class_name or "fenetre" in class_name:
                elements["windows"].append(element)
            elif "column" in class_name or "colonne" in class_name:
                elements["columns"].append({
                    "x": center_x,
                    "y": center_y,
                    "diameter": max(width, height)
                })
            elif "stair" in class_name or "escalier" in class_name:
                elements["stairs"].append(element)
        
        return elements

