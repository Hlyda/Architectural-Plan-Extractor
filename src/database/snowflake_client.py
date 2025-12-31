"""Client Snowflake pour stockage et gestion des données"""

from typing import List, Dict, Optional, Any
import snowflake.connector
from snowflake.connector import DictCursor
from loguru import logger
from src.utils.config import SNOWFLAKE_CONFIG


class SnowflakeClient:
    """Client pour interaction avec Snowflake"""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Args:
            config: Configuration Snowflake (optionnel, utilise config par défaut)
        """
        self.config = config or SNOWFLAKE_CONFIG
        self.conn = None
    
    def connect(self):
        """Établit la connexion à Snowflake"""
        try:
            self.conn = snowflake.connector.connect(
                account=self.config["account"],
                user=self.config["user"],
                password=self.config["password"],
                warehouse=self.config["warehouse"],
                database=self.config["database"],
                schema=self.config["schema"],
                role=self.config["role"]
            )
            logger.info("Connexion Snowflake établie")
        except Exception as e:
            logger.error(f"Erreur de connexion Snowflake: {e}")
            raise
    
    def disconnect(self):
        """Ferme la connexion"""
        if self.conn:
            self.conn.close()
            logger.info("Connexion Snowflake fermée")
    
    def execute_query(self, query: str, params: Optional[Dict] = None) -> List[Dict]:
        """
        Exécute une requête SQL
        
        Args:
            query: Requête SQL
            params: Paramètres (optionnel)
            
        Returns:
            Résultats sous forme de liste de dictionnaires
        """
        if not self.conn:
            self.connect()
        
        try:
            cursor = self.conn.cursor(DictCursor)
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            results = cursor.fetchall()
            cursor.close()
            return results
        except Exception as e:
            logger.error(f"Erreur lors de l'exécution de la requête: {e}")
            raise
    
    def insert_annotation(
        self,
        image_id: str,
        element_type: str,
        bbox: List[float],
        segmentation: Optional[List] = None,
        keypoints: Optional[List] = None,
        confidence: float = 1.0
    ) -> str:
        """
        Insère une annotation dans la base
        
        Args:
            image_id: ID de l'image
            element_type: Type d'élément (door, window, wall, etc.)
            bbox: Bounding box [x1, y1, x2, y2]
            segmentation: Masque de segmentation (optionnel)
            keypoints: Points clés (optionnel)
            confidence: Score de confiance
            
        Returns:
            ID de l'annotation créée
        """
        import json
        import uuid
        
        annotation_id = str(uuid.uuid4())
        
        query = """
        INSERT INTO annotations (
            id, image_id, element_type, bbox, segmentation, keypoints, confidence, created_at
        ) VALUES (
            %(id)s, %(image_id)s, %(element_type)s, %(bbox)s, %(segmentation)s, %(keypoints)s, %(confidence)s, CURRENT_TIMESTAMP()
        )
        """
        
        params = {
            "id": annotation_id,
            "image_id": image_id,
            "element_type": element_type,
            "bbox": json.dumps(bbox),
            "segmentation": json.dumps(segmentation) if segmentation else None,
            "keypoints": json.dumps(keypoints) if keypoints else None,
            "confidence": confidence
        }
        
        self.execute_query(query, params)
        logger.info(f"Annotation insérée: {annotation_id}")
        return annotation_id
    
    def get_annotations(self, image_id: Optional[str] = None) -> List[Dict]:
        """
        Récupère les annotations
        
        Args:
            image_id: ID de l'image (optionnel, tous si None)
            
        Returns:
            Liste d'annotations
        """
        if image_id:
            query = "SELECT * FROM annotations WHERE image_id = %(image_id)s"
            params = {"image_id": image_id}
        else:
            query = "SELECT * FROM annotations ORDER BY created_at DESC"
            params = None
        
        return self.execute_query(query, params)
    
    def create_tables(self):
        """Crée les tables nécessaires dans Snowflake"""
        queries = [
            """
            CREATE TABLE IF NOT EXISTS raw_pdfs (
                id VARCHAR PRIMARY KEY,
                filename VARCHAR,
                file_path VARCHAR,
                file_size BIGINT,
                page_count INT,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS processed_images (
                id VARCHAR PRIMARY KEY,
                pdf_id VARCHAR,
                page_number INT,
                image_path VARCHAR,
                width INT,
                height INT,
                processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS annotations (
                id VARCHAR PRIMARY KEY,
                image_id VARCHAR,
                element_type VARCHAR,
                bbox VARIANT,
                segmentation VARIANT,
                keypoints VARIANT,
                confidence FLOAT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS model_predictions (
                id VARCHAR PRIMARY KEY,
                image_id VARCHAR,
                model_version VARCHAR,
                predictions VARIANT,
                confidence_avg FLOAT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS synthetic_data (
                id VARCHAR PRIMARY KEY,
                scenario_json VARIANT,
                image_path VARCHAR,
                generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
            )
            """
        ]
        
        for query in queries:
            try:
                self.execute_query(query)
                logger.debug("Table créée/vérifiée")
            except Exception as e:
                logger.warning(f"Erreur lors de la création de table: {e}")
        
        logger.info("Tables Snowflake créées/vérifiées")

