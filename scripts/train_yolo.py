"""Script pour entraîner les modèles YOLO"""

import argparse
from pathlib import Path
from loguru import logger
from src.models.yolo_detector import YOLODetector


def main():
    parser = argparse.ArgumentParser(description="Entraîner un modèle YOLO")
    parser.add_argument(
        "--task",
        type=str,
        default="detect",
        choices=["detect", "segment", "pose"],
        help="Type de tâche"
    )
    parser.add_argument(
        "--data",
        type=str,
        required=True,
        help="Chemin vers le fichier YAML de données"
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=100,
        help="Nombre d'époques"
    )
    parser.add_argument(
        "--imgsz",
        type=int,
        default=640,
        help="Taille des images"
    )
    parser.add_argument(
        "--batch",
        type=int,
        default=16,
        help="Taille du batch"
    )
    parser.add_argument(
        "--device",
        type=str,
        default="cuda",
        help="Device (cuda, cpu, mps)"
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Chemin vers le modèle de base (optionnel)"
    )
    
    args = parser.parse_args()
    
    logger.info(f"Début de l'entraînement - Task: {args.task}")
    
    # Initialiser le détecteur
    detector = YOLODetector(
        model_path=args.model,
        task=args.task
    )
    
    # Vérifier que le fichier de données existe
    data_path = Path(args.data)
    if not data_path.exists():
        logger.error(f"Fichier de données non trouvé: {data_path}")
        return
    
    # Entraîner
    best_model = detector.train(
        data_yaml=str(data_path),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device
    )
    
    logger.info(f"Entraînement terminé. Meilleur modèle: {best_model}")


if __name__ == "__main__":
    main()

