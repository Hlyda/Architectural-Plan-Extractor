"""Script pour initialiser Snowflake"""

from loguru import logger
from src.database.snowflake_client import SnowflakeClient


def main():
    logger.info("Initialisation de Snowflake...")
    
    client = SnowflakeClient()
    
    try:
        client.connect()
        client.create_tables()
        logger.info("Snowflake initialisé avec succès")
    except Exception as e:
        logger.error(f"Erreur lors de l'initialisation: {e}")
        raise
    finally:
        client.disconnect()


if __name__ == "__main__":
    main()

