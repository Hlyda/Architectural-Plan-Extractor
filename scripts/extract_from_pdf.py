"""Script pour extraire des plans depuis PDF"""

import argparse
from pathlib import Path
from loguru import logger
from src.data.pdf_processor import PDFProcessor
from src.models.yolo_detector import YOLODetector
from src.export.cad_exporter import CADExporter


def main():
    parser = argparse.ArgumentParser(description="Extraire des plans depuis PDF")
    parser.add_argument(
        "--input",
        type=str,
        required=True,
        help="Chemin vers le fichier PDF"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output",
        help="Répertoire de sortie"
    )
    parser.add_argument(
        "--format",
        type=str,
        default="dxf",
        choices=["dxf", "json", "both"],
        help="Format de sortie"
    )
    parser.add_argument(
        "--task",
        type=str,
        default="detect",
        choices=["detect", "segment", "pose"],
        help="Type de tâche YOLO"
    )
    parser.add_argument(
        "--confidence",
        type=float,
        default=0.25,
        help="Seuil de confiance"
    )
    parser.add_argument(
        "--preprocess",
        action="store_true",
        help="Prétraiter les images"
    )
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    if not input_path.exists():
        logger.error(f"Fichier PDF non trouvé: {input_path}")
        return
    
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Extraction depuis {input_path}")
    
    # Initialiser les processeurs
    pdf_processor = PDFProcessor(dpi=300)
    detector = YOLODetector(
        task=args.task,
        confidence=args.confidence
    )
    exporter = CADExporter()
    
    # Extraire les images
    images = pdf_processor.extract_images(
        str(input_path),
        output_dir=str(output_dir / "extracted")
    )
    
    logger.info(f"{len(images)} pages extraites")
    
    # Traiter chaque page
    all_elements = []
    for i, img_array in enumerate(images):
        logger.info(f"Traitement de la page {i+1}/{len(images)}")
        
        # Prétraitement
        if args.preprocess:
            img_array = pdf_processor.preprocess_image(img_array)
        
        # Détection
        detections = detector.detect(img_array)
        logger.info(f"  {len(detections)} éléments détectés")
        
        # Convertir en éléments
        elements = exporter.convert_detections_to_elements(
            detections,
            img_array.shape
        )
        elements["page"] = i + 1
        all_elements.append(elements)
        
        # Export
        if args.format in ["dxf", "both"]:
            dxf_path = output_dir / f"page_{i+1:03d}.dxf"
            exporter.export_to_dxf(elements, str(dxf_path))
            logger.info(f"  DXF exporté: {dxf_path}")
        
        if args.format in ["json", "both"]:
            json_path = output_dir / f"page_{i+1:03d}.json"
            exporter.export_to_json(
                elements,
                str(json_path),
                metadata={"source_pdf": str(input_path), "page": i + 1}
            )
            logger.info(f"  JSON exporté: {json_path}")
    
    # Export global
    if args.format in ["json", "both"]:
        global_json = output_dir / "all_pages.json"
        exporter.export_to_json(
            {"pages": all_elements},
            str(global_json),
            metadata={"source_pdf": str(input_path), "total_pages": len(images)}
        )
        logger.info(f"JSON global exporté: {global_json}")
    
    logger.info("Extraction terminée")


if __name__ == "__main__":
    main()

