"""Traitement et extraction de contenu depuis PDF"""

import fitz  # PyMuPDF
from pathlib import Path
from typing import List, Tuple, Optional
import numpy as np
from PIL import Image
import cv2
import io
from loguru import logger

# Import optionnel de pdf2image (nécessite Poppler)
try:
    from pdf2image import convert_from_path
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False
    logger.warning("pdf2image non disponible. Utilisation de PyMuPDF uniquement.")


class PDFProcessor:
    """Processeur de fichiers PDF pour extraction d'images"""
    
    def __init__(self, dpi: int = 300):
        """
        Args:
            dpi: Résolution DPI pour la conversion PDF -> Image
        """
        self.dpi = dpi
    
    def extract_images(self, pdf_path: str, output_dir: Optional[str] = None) -> List[np.ndarray]:
        """
        Extrait les images de toutes les pages d'un PDF
        
        Args:
            pdf_path: Chemin vers le fichier PDF
            output_dir: Répertoire de sortie (optionnel)
            
        Returns:
            Liste d'images numpy arrays
        """
        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF non trouvé: {pdf_path}")
        
        logger.info(f"Extraction d'images depuis {pdf_path}")
        
        # Méthode 1: Essayer pdf2image si disponible (meilleure qualité)
        if PDF2IMAGE_AVAILABLE:
            try:
                images = convert_from_path(
                    str(pdf_path),
                    dpi=self.dpi,
                    fmt='png'
                )
                
                numpy_images = []
                for i, pil_image in enumerate(images):
                    img_array = np.array(pil_image)
                    
                    if output_dir:
                        output_path = Path(output_dir) / f"page_{i+1:03d}.png"
                        output_path.parent.mkdir(parents=True, exist_ok=True)
                        pil_image.save(output_path)
                        logger.debug(f"Image sauvegardée: {output_path}")
                    
                    numpy_images.append(img_array)
                
                logger.info(f"{len(numpy_images)} pages extraites (pdf2image)")
                return numpy_images
                
            except Exception as e:
                logger.warning(f"pdf2image a échoué: {e}. Utilisation de PyMuPDF comme alternative.")
        
        # Méthode 2: PyMuPDF (ne nécessite pas Poppler)
        try:
            doc = fitz.open(str(pdf_path))
            numpy_images = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Convertir la page en image (matrice)
                # zoom = dpi / 72 (72 est le DPI par défaut)
                zoom = self.dpi / 72.0
                mat = fitz.Matrix(zoom, zoom)
                pix = page.get_pixmap(matrix=mat)
                
                # Convertir en PIL Image puis numpy
                img_data = pix.tobytes("png")
                pil_image = Image.open(io.BytesIO(img_data))
                img_array = np.array(pil_image)
                
                numpy_images.append(img_array)
                
                # Sauvegarder si output_dir spécifié
                if output_dir:
                    output_path = Path(output_dir) / f"page_{page_num+1:03d}.png"
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    pil_image.save(output_path)
                    logger.debug(f"Image sauvegardée: {output_path}")
            
            doc.close()
            logger.info(f"{len(numpy_images)} pages extraites (PyMuPDF)")
            return numpy_images
            
        except Exception as e:
            logger.error(f"Erreur lors de l'extraction avec PyMuPDF: {e}")
            raise
    
    def extract_text(self, pdf_path: str) -> List[dict]:
        """
        Extrait le texte et les métadonnées d'un PDF
        
        Args:
            pdf_path: Chemin vers le fichier PDF
            
        Returns:
            Liste de dictionnaires avec texte et métadonnées par page
        """
        pdf_path = Path(pdf_path)
        doc = fitz.open(str(pdf_path))
        
        pages_data = []
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            
            pages_data.append({
                "page": page_num + 1,
                "text": text,
                "width": page.rect.width,
                "height": page.rect.height,
            })
        
        doc.close()
        return pages_data
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Prétraite une image pour améliorer la détection
        
        Args:
            image: Image numpy array (RGB)
            
        Returns:
            Image prétraitée
        """
        # Convertir RGB -> BGR pour OpenCV
        if len(image.shape) == 3 and image.shape[2] == 3:
            bgr_image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            bgr_image = image
        
        # Dénuiser
        denoised = cv2.fastNlMeansDenoisingColored(bgr_image, None, 10, 10, 7, 21)
        
        # Amélioration du contraste
        lab = cv2.cvtColor(denoised, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        enhanced = cv2.merge([l, a, b])
        enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
        
        # Convertir BGR -> RGB
        rgb_image = cv2.cvtColor(enhanced, cv2.COLOR_BGR2RGB)
        
        return rgb_image
    
    def extract_vector_content(self, pdf_path: str) -> List[dict]:
        """
        Extrait le contenu vectoriel (lignes, courbes) d'un PDF
        
        Args:
            pdf_path: Chemin vers le fichier PDF
            
        Returns:
            Liste de dictionnaires avec éléments vectoriels par page
        """
        pdf_path = Path(pdf_path)
        doc = fitz.open(str(pdf_path))
        
        vector_data = []
        for page_num in range(len(doc)):
            page = doc[page_num]
            paths = page.get_drawings()
            
            page_vectors = []
            for path in paths:
                # Extraire les points des chemins
                points = []
                for item in path["items"]:
                    if item[0] == "l":  # ligne
                        points.append({"type": "line", "points": item[1:]})
                    elif item[0] == "c":  # courbe
                        points.append({"type": "curve", "points": item[1:]})
                
                page_vectors.append({
                    "rect": path["rect"],
                    "items": points,
                })
            
            vector_data.append({
                "page": page_num + 1,
                "vectors": page_vectors,
            })
        
        doc.close()
        return vector_data

