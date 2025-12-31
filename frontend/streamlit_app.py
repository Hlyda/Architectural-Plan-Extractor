"""Interface Streamlit pour tester l'extraction de plans"""

import streamlit as st
import numpy as np
from PIL import Image
from pathlib import Path
import sys
import json

# Ajouter le répertoire src au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data.pdf_processor import PDFProcessor
from src.models.yolo_detector import YOLODetector
from src.export.cad_exporter import CADExporter
from src.annotation.active_learning import ActiveLearning
from loguru import logger

# Configuration de la page
st.set_page_config(
    page_title="Extraction de Plans Architecturaux",
    page_icon="🏗️",
    layout="wide"
)

# Titre
st.title("🏗️ Extraction de Plans Numériques")
st.markdown("Outil d'extraction automatique de plans à partir de PDF")

# Sidebar
st.sidebar.header("Configuration")

# Sélection du mode
mode = st.sidebar.selectbox(
    "Mode",
    ["Extraction PDF", "Génération de données", "Annotation", "Visualisation"]
)

# Configuration YOLO
st.sidebar.subheader("Paramètres YOLO")
confidence_threshold = st.sidebar.slider("Seuil de confiance", 0.0, 1.0, 0.25, 0.05)
iou_threshold = st.sidebar.slider("Seuil IoU", 0.0, 1.0, 0.45, 0.05)
task_type = st.sidebar.selectbox("Type de tâche", ["detect", "segment", "pose"])

# Mode: Extraction PDF
if mode == "Extraction PDF":
    st.header("Extraction depuis PDF")
    
    uploaded_file = st.file_uploader(
        "Télécharger un PDF",
        type=["pdf"],
        help="Téléchargez un fichier PDF contenant un plan architectural"
    )
    
    if uploaded_file is not None:
        # Sauvegarder temporairement
        temp_dir = Path("temp")
        temp_dir.mkdir(exist_ok=True)
        pdf_path = temp_dir / uploaded_file.name
        
        with open(pdf_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        st.success(f"Fichier téléchargé: {uploaded_file.name}")
        
        # Options d'extraction
        col1, col2 = st.columns(2)
        with col1:
            extract_images = st.checkbox("Extraire les images", value=True)
            preprocess = st.checkbox("Prétraiter les images", value=True)
        with col2:
            detect_elements = st.checkbox("Détecter les éléments", value=True)
            export_cad = st.checkbox("Exporter en CAD", value=False)
        
        if st.button("Lancer l'extraction", type="primary"):
            with st.spinner("Traitement en cours..."):
                try:
                    # Initialiser les processeurs
                    pdf_processor = PDFProcessor(dpi=300)
                    detector = YOLODetector(
                        task=task_type,
                        confidence=confidence_threshold,
                        iou=iou_threshold
                    )
                    exporter = CADExporter()
                    
                    # Extraire les images
                    if extract_images:
                        images = pdf_processor.extract_images(
                            str(pdf_path),
                            output_dir=temp_dir / "extracted"
                        )
                        st.success(f"{len(images)} pages extraites")
                        
                        # Afficher les images
                        for i, img_array in enumerate(images):
                            st.subheader(f"Page {i+1}")
                            
                            # Prétraitement
                            if preprocess:
                                img_array = pdf_processor.preprocess_image(img_array)
                            
                            # Détection
                            if detect_elements:
                                detections = detector.detect(img_array)
                                
                                # Afficher les résultats
                                if len(detections) == 0:
                                    st.warning("⚠️ **0 éléments détectés**")
                                    st.info(
                                        "💡 **Pourquoi ?** Le modèle YOLO pré-entraîné par défaut ne reconnaît pas les éléments architecturaux "
                                        "(murs, portes, fenêtres). Il détecte des objets génériques (personnes, voitures, etc.).\n\n"
                                        "📚 **Solution :** Vous devez entraîner un modèle personnalisé sur des données de plans architecturaux annotées. "
                                        "Voir `docs/ENTRAINEMENT_MODELE.md` pour les instructions."
                                    )
                                    st.image(img_array, caption=f"Page {i+1} (sans détections)")
                                else:
                                    st.write(f"**{len(detections)} éléments détectés**")
                                
                                # Visualiser les détections
                                from PIL import ImageDraw, ImageFont
                                pil_image = Image.fromarray(img_array)
                                draw = ImageDraw.Draw(pil_image)
                                
                                for det in detections:
                                    bbox = det["bbox"]
                                    x1, y1, x2, y2 = bbox
                                    
                                    # Dessiner la bbox
                                    draw.rectangle(
                                        [(x1, y1), (x2, y2)],
                                        outline="red",
                                        width=3
                                    )
                                    
                                    # Ajouter le label
                                    label = f"{det['class_name']} ({det['confidence']:.2f})"
                                    draw.text((x1, y1 - 20), label, fill="red")
                                
                                st.image(pil_image, caption=f"Page {i+1} avec détections")
                                
                                # Export CAD
                                if export_cad:
                                    elements = exporter.convert_detections_to_elements(
                                        detections,
                                        img_array.shape
                                    )
                                    
                                    output_dxf = temp_dir / f"output_page_{i+1}.dxf"
                                    exporter.export_to_dxf(elements, str(output_dxf))
                                    
                                    with open(output_dxf, "rb") as f:
                                        st.download_button(
                                            label=f"Télécharger DXF - Page {i+1}",
                                            data=f.read(),
                                            file_name=f"plan_page_{i+1}.dxf",
                                            mime="application/dxf"
                                        )
                            else:
                                st.image(img_array, caption=f"Page {i+1}")
                    
                except FileNotFoundError as e:
                    st.error(f"❌ Fichier non trouvé: {str(e)}")
                    logger.exception(e)
                except Exception as e:
                    error_msg = str(e)
                    st.error(f"❌ Erreur: {error_msg}")
                    # Messages d'aide spécifiques pour Poppler
                    if "poppler" in error_msg.lower() or "Unable to get page count" in error_msg:
                        st.info("💡 **Solution** : Le projet utilise automatiquement PyMuPDF qui ne nécessite pas Poppler. "
                               "Si l'erreur persiste, vérifiez que le PDF n'est pas corrompu.")
                        st.info("📖 Pour installer Poppler (optionnel), voir `docs/INSTALLATION_POPPLER.md`")
                    logger.exception(e)

# Mode: Génération de données
elif mode == "Génération de données":
    st.header("Génération de données synthétiques")
    
    col1, col2 = st.columns(2)
    with col1:
        count = st.number_input("Nombre de scénarios", min_value=1, max_value=1000, value=100)
        llm_provider = st.selectbox("Provider LLM", ["anthropic", "openai"])
    with col2:
        output_dir = st.text_input("Répertoire de sortie", value="data/synthetic")
        generate_images = st.checkbox("Générer des images", value=True)
    
    if st.button("Générer", type="primary"):
        with st.spinner("Génération en cours..."):
            try:
                from src.data.data_generator import SyntheticDataGenerator
                
                generator = SyntheticDataGenerator(llm_provider=llm_provider)
                scenarios = generator.generate_scenarios(
                    count=count,
                    output_path=Path(output_dir) / "scenarios.json"
                )
                
                st.success(f"{len(scenarios)} scénarios générés")
                
                # Afficher un exemple
                if scenarios:
                    st.subheader("Exemple de scénario")
                    st.json(scenarios[0])
                    
                    # Générer une image si demandé
                    if generate_images and st.button("Générer une image d'exemple"):
                        img_path = generator.generate_image_from_scenario(
                            scenarios[0],
                            str(Path(output_dir) / "example.png")
                        )
                        st.image(img_path, caption="Plan généré")
                
            except ValueError as e:
                # Erreurs de configuration (clés API manquantes, etc.)
                st.error(f"⚠️ Erreur de configuration: {str(e)}")
                st.info("💡 Vérifiez que vous avez configuré les clés API dans le fichier `.env`")
                logger.exception(e)
            except Exception as e:
                error_msg = str(e)
                st.error(f"❌ Erreur: {error_msg}")
                # Afficher des conseils selon le type d'erreur
                if "404" in error_msg or "not_found" in error_msg.lower():
                    st.warning("🔍 Le modèle LLM spécifié n'existe pas. Vérifiez la version du modèle.")
                elif "401" in error_msg or "unauthorized" in error_msg.lower():
                    st.warning("🔑 Clé API invalide. Vérifiez votre clé API dans le fichier `.env`")
                elif "rate_limit" in error_msg.lower():
                    st.warning("⏱️ Limite de taux atteinte. Attendez un moment avant de réessayer.")
                logger.exception(e)

# Mode: Annotation
elif mode == "Annotation":
    st.header("Annotation avec Active Learning")
    
    uploaded_image = st.file_uploader(
        "Télécharger une image",
        type=["png", "jpg", "jpeg"],
        help="Image de plan à annoter"
    )
    
    if uploaded_image is not None:
        image = Image.open(uploaded_image)
        img_array = np.array(image)
        
        st.image(image, caption="Image à annoter")
        
        if st.button("Suggérer des annotations", type="primary"):
            with st.spinner("Analyse en cours..."):
                try:
                    detector = YOLODetector(
                        task=task_type,
                        confidence=confidence_threshold,
                        iou=iou_threshold
                    )
                    active_learning = ActiveLearning(detector=detector)
                    
                    suggestions = active_learning.suggest_annotations(img_array)
                    
                    st.success(f"{len(suggestions)} annotations suggérées")
                    
                    # Visualiser
                    from PIL import ImageDraw
                    annotated_image = image.copy()
                    draw = ImageDraw.Draw(annotated_image)
                    
                    for sug in suggestions:
                        bbox = sug["bbox"]
                        x1, y1, x2, y2 = bbox
                        
                        color = "red" if sug["needs_review"] else "green"
                        draw.rectangle(
                            [(x1, y1), (x2, y2)],
                            outline=color,
                            width=2
                        )
                        draw.text(
                            (x1, y1 - 15),
                            f"{sug['label']} ({sug['confidence']:.2f})",
                            fill=color
                        )
                    
                    st.image(annotated_image, caption="Annotations suggérées")
                    
                    # Afficher les détails
                    st.subheader("Détails des annotations")
                    st.dataframe(suggestions)
                    
                except Exception as e:
                    st.error(f"Erreur: {str(e)}")
                    logger.exception(e)

# Mode: Visualisation
elif mode == "Visualisation":
    st.header("Visualisation des résultats")
    
    # Charger un fichier JSON de résultats
    uploaded_json = st.file_uploader(
        "Télécharger un fichier JSON de résultats",
        type=["json"]
    )
    
    if uploaded_json is not None:
        data = json.load(uploaded_json)
        st.json(data)
        
        # Visualiser les éléments si disponibles
        if "elements" in data:
            st.subheader("Éléments détectés")
            elements = data["elements"]
            
            for element_type, items in elements.items():
                st.write(f"**{element_type.capitalize()}**: {len(items)}")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("### À propos")
st.sidebar.info(
    "Cet outil utilise YOLO v11 pour la détection d'éléments architecturaux "
    "dans les plans PDF."
)

