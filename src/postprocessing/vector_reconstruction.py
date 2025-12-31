"""Reconstruction vectorielle à partir de détections"""

from typing import List, Dict, Tuple
import numpy as np
from loguru import logger


class VectorReconstructor:
    """Reconstruit des éléments vectoriels à partir de détections"""
    
    def __init__(self, tolerance: float = 5.0):
        """
        Args:
            tolerance: Tolérance en pixels pour fusionner les lignes
        """
        self.tolerance = tolerance
    
    def reconstruct_walls(self, detections: List[Dict]) -> List[Dict]:
        """
        Reconstruit les murs à partir de détections
        
        Args:
            detections: Liste de détections de murs
            
        Returns:
            Liste de murs reconstruits
        """
        walls = []
        
        for det in detections:
            if "wall" in det.get("class_name", "").lower():
                bbox = det["bbox"]
                x1, y1, x2, y2 = bbox
                
                # Déterminer si le mur est horizontal ou vertical
                width = abs(x2 - x1)
                height = abs(y2 - y1)
                
                if width > height:
                    # Mur horizontal
                    walls.append({
                        "x1": min(x1, x2),
                        "y1": (y1 + y2) / 2,
                        "x2": max(x1, x2),
                        "y2": (y1 + y2) / 2,
                        "thickness": height,
                        "type": "horizontal"
                    })
                else:
                    # Mur vertical
                    walls.append({
                        "x1": (x1 + x2) / 2,
                        "y1": min(y1, y2),
                        "x2": (x1 + x2) / 2,
                        "y2": max(y1, y2),
                        "thickness": width,
                        "type": "vertical"
                    })
        
        # Fusionner les murs proches
        merged_walls = self._merge_walls(walls)
        
        return merged_walls
    
    def _merge_walls(self, walls: List[Dict]) -> List[Dict]:
        """Fusionne les murs proches"""
        if not walls:
            return []
        
        merged = []
        used = set()
        
        for i, wall1 in enumerate(walls):
            if i in used:
                continue
            
            current_wall = wall1.copy()
            
            for j, wall2 in enumerate(walls[i+1:], start=i+1):
                if j in used:
                    continue
                
                if self._walls_close(current_wall, wall2):
                    # Fusionner
                    current_wall = self._merge_two_walls(current_wall, wall2)
                    used.add(j)
            
            merged.append(current_wall)
            used.add(i)
        
        return merged
    
    def _walls_close(self, wall1: Dict, wall2: Dict) -> bool:
        """Vérifie si deux murs sont proches"""
        # Distance entre les extrémités
        dist1 = np.sqrt((wall1["x1"] - wall2["x1"])**2 + (wall1["y1"] - wall2["y1"])**2)
        dist2 = np.sqrt((wall1["x2"] - wall2["x2"])**2 + (wall1["y2"] - wall2["y2"])**2)
        
        return min(dist1, dist2) < self.tolerance
    
    def _merge_two_walls(self, wall1: Dict, wall2: Dict) -> Dict:
        """Fusionne deux murs"""
        # Prendre les extrémités les plus éloignées
        points = [
            (wall1["x1"], wall1["y1"]),
            (wall1["x2"], wall1["y2"]),
            (wall2["x1"], wall2["y1"]),
            (wall2["x2"], wall2["y2"])
        ]
        
        # Trouver les deux points les plus éloignés
        max_dist = 0
        best_pair = None
        
        for i in range(len(points)):
            for j in range(i+1, len(points)):
                dist = np.sqrt(
                    (points[i][0] - points[j][0])**2 +
                    (points[i][1] - points[j][1])**2
                )
                if dist > max_dist:
                    max_dist = dist
                    best_pair = (i, j)
        
        if best_pair:
            p1, p2 = points[best_pair[0]], points[best_pair[1]]
            return {
                "x1": p1[0],
                "y1": p1[1],
                "x2": p2[0],
                "y2": p2[1],
                "thickness": (wall1.get("thickness", 0) + wall2.get("thickness", 0)) / 2,
                "type": wall1.get("type", "unknown")
            }
        
        return wall1
    
    def clean_noise(self, detections: List[Dict], min_area: float = 100.0) -> List[Dict]:
        """
        Supprime le bruit (petites détections)
        
        Args:
            detections: Liste de détections
            min_area: Surface minimale pour garder une détection
            
        Returns:
            Détections nettoyées
        """
        cleaned = []
        
        for det in detections:
            bbox = det["bbox"]
            x1, y1, x2, y2 = bbox
            area = abs((x2 - x1) * (y2 - y1))
            
            if area >= min_area:
                cleaned.append(det)
        
        logger.debug(f"Nettoyage: {len(detections)} -> {len(cleaned)} détections")
        return cleaned

