"""Tests pour PDFProcessor"""

import pytest
from pathlib import Path
from src.data.pdf_processor import PDFProcessor
import numpy as np


@pytest.fixture
def pdf_processor():
    return PDFProcessor(dpi=150)  # DPI réduit pour les tests


def test_extract_images(pdf_processor, tmp_path):
    """Test d'extraction d'images depuis PDF"""
    # Note: Nécessite un PDF de test
    # Ce test nécessite un fichier PDF réel
    pass


def test_preprocess_image(pdf_processor):
    """Test de prétraitement d'image"""
    # Créer une image de test
    test_image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    
    processed = pdf_processor.preprocess_image(test_image)
    
    assert processed.shape == test_image.shape
    assert processed.dtype == test_image.dtype


def test_extract_text(pdf_processor, tmp_path):
    """Test d'extraction de texte"""
    # Note: Nécessite un PDF de test
    pass

