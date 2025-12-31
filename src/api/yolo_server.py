"""Serveur FastAPI pour YOLO (Active Learning)"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import numpy as np
from PIL import Image
import io
from loguru import logger
from src.models.yolo_detector import YOLODetector

app = FastAPI(title="YOLO Server for Active Learning")

# Initialiser le détecteur
detector = YOLODetector()


@app.get("/")
async def root():
    return {"message": "YOLO Server for Active Learning"}


@app.post("/detect")
async def detect(file: UploadFile = File(...)):
    """Endpoint pour la détection"""
    try:
        # Lire l'image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        img_array = np.array(image)
        
        # Détecter
        detections = detector.detect(img_array)
        
        return JSONResponse({
            "detections": detections,
            "count": len(detections)
        })
    except Exception as e:
        logger.error(f"Erreur lors de la détection: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/segment")
async def segment(file: UploadFile = File(...)):
    """Endpoint pour la segmentation"""
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        img_array = np.array(image)
        
        segments = detector.segment(img_array)
        
        return JSONResponse({
            "segments": segments,
            "count": len(segments)
        })
    except Exception as e:
        logger.error(f"Erreur lors de la segmentation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/keypoints")
async def keypoints(file: UploadFile = File(...)):
    """Endpoint pour les keypoints"""
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        img_array = np.array(image)
        
        detections = detector.detect_keypoints(img_array)
        
        return JSONResponse({
            "detections": detections,
            "count": len(detections)
        })
    except Exception as e:
        logger.error(f"Erreur lors de la détection de keypoints: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy"}

