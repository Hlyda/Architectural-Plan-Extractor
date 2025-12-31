"""Configuration et gestion des variables d'environnement"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from loguru import logger

# Charger les variables d'environnement
load_dotenv()

# Chemins de base
BASE_DIR = Path(__file__).parent.parent.parent
DATA_DIR = BASE_DIR / os.getenv("DATA_DIR", "data")
MODELS_DIR = BASE_DIR / os.getenv("MODELS_DIR", "models")
OUTPUT_DIR = BASE_DIR / os.getenv("OUTPUT_DIR", "output")

# Créer les répertoires si nécessaire
DATA_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# Configuration LLM
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Configuration Snowflake
SNOWFLAKE_CONFIG = {
    "account": os.getenv("SNOWFLAKE_ACCOUNT"),
    "user": os.getenv("SNOWFLAKE_USER"),
    "password": os.getenv("SNOWFLAKE_PASSWORD"),
    "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE", "COMPUTE_WH"),
    "database": os.getenv("SNOWFLAKE_DATABASE", "ARCHITECTURAL_PLANS"),
    "schema": os.getenv("SNOWFLAKE_SCHEMA", "PUBLIC"),
    "role": os.getenv("SNOWFLAKE_ROLE", "ACCOUNTADMIN"),
}

# Configuration YOLO
YOLO_CONFIG = {
    "model_path": os.getenv("YOLO_MODEL_PATH", "models/detection/best.pt"),
    "confidence_threshold": float(os.getenv("YOLO_CONFIDENCE_THRESHOLD", "0.25")),
    "iou_threshold": float(os.getenv("YOLO_IOU_THRESHOLD", "0.45")),
}

# Configuration Label Studio
LABEL_STUDIO_URL = os.getenv("LABEL_STUDIO_URL", "http://localhost:8080")
LABEL_STUDIO_API_KEY = os.getenv("LABEL_STUDIO_API_KEY")

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
logger.add(
    os.getenv("LOG_FILE", "logs/app.log"),
    rotation="10 MB",
    retention="7 days",
    level=LOG_LEVEL,
)


def validate_config() -> bool:
    """Valide la configuration"""
    errors = []
    
    if not ANTHROPIC_API_KEY and not OPENAI_API_KEY:
        errors.append("Au moins une clé API LLM (ANTHROPIC ou OPENAI) est requise")
    
    if not all([
        SNOWFLAKE_CONFIG["account"],
        SNOWFLAKE_CONFIG["user"],
        SNOWFLAKE_CONFIG["password"],
    ]):
        errors.append("Configuration Snowflake incomplète")
    
    if errors:
        logger.error("Erreurs de configuration:")
        for error in errors:
            logger.error(f"  - {error}")
        return False
    
    logger.info("Configuration validée avec succès")
    return True

