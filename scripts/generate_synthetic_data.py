"""Script pour générer des données synthétiques"""

import argparse
from pathlib import Path
from loguru import logger
from src.data.data_generator import SyntheticDataGenerator


def main():
    parser = argparse.ArgumentParser(description="Générer des données synthétiques")
    parser.add_argument(
        "--count",
        type=int,
        default=100,
        help="Nombre de scénarios à générer"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="data/synthetic",
        help="Répertoire de sortie"
    )
    parser.add_argument(
        "--provider",
        type=str,
        default="anthropic",
        choices=["anthropic", "openai"],
        help="Provider LLM"
    )
    parser.add_argument(
        "--generate-images",
        action="store_true",
        help="Générer aussi les images"
    )
    
    args = parser.parse_args()
    
    logger.info(f"Génération de {args.count} scénarios")
    
    # Initialiser le générateur
    generator = SyntheticDataGenerator(llm_provider=args.provider)
    
    # Générer les scénarios
    scenarios = generator.generate_scenarios(
        count=args.count,
        output_path=Path(args.output) / "scenarios.json"
    )
    
    logger.info(f"{len(scenarios)} scénarios générés")
    
    # Générer les images si demandé
    if args.generate_images:
        logger.info("Génération des images...")
        output_dir = Path(args.output) / "images"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for i, scenario in enumerate(scenarios):
            img_path = output_dir / f"scenario_{i+1:04d}.png"
            generator.generate_image_from_scenario(
                scenario,
                str(img_path)
            )
            if (i + 1) % 10 == 0:
                logger.info(f"{i + 1}/{len(scenarios)} images générées")
        
        logger.info(f"Toutes les images générées dans {output_dir}")


if __name__ == "__main__":
    main()

