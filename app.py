"""
CareerSmart - AI-Powered Resume Screening Application
Main entry point for the modular application.
"""
import os
import secrets
from datetime import timedelta
from flask import Flask
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import NLP and processing libraries
import numpy as np
import re
from typing import List, Tuple, Dict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# BERT & Spacy (Dynamic loading for performance)
try:
    from sentence_transformers import SentenceTransformer
    BERT_AVAILABLE = True
except Exception:
    BERT_AVAILABLE = False

try:
    import spacy
    from spacy.util import get_installed_models
    installed = get_installed_models()
    if "en_core_web_sm" in installed:
        nlp = spacy.load("en_core_web_sm")
    else:
        nlp = None
    NER_AVAILABLE = nlp is not None
except Exception:
    nlp = None
    NER_AVAILABLE = False

# Document processing availability
try:
    from PyPDF2 import PdfReader
    PDF_AVAILABLE = True
except Exception:
    PDF_AVAILABLE = False

try:
    from docx import Document
    DOCX_AVAILABLE = True
except Exception:
    DOCX_AVAILABLE = False

try:
    import pytesseract
    from pdf2image import convert_from_path
    from PIL import Image
    OCR_AVAILABLE = True
except Exception:
    OCR_AVAILABLE = False

# Import local modules
from models import init_db, clean_text

# App Config
APP_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(APP_DIR, "uploads")

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(24))
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)

# ==================== NLP Module ====================
class NLPModule:
    """Consolidated NLP operations used by routes."""
    
    _bert_model = None

    @classmethod
    def get_bert_model(cls):
        """Lazy-load BERT to save memory on startups."""
        if BERT_AVAILABLE and cls._bert_model is None:
            try:
                cls._bert_model = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                print(f"Error loading BERT: {e}")
        return cls._bert_model

    @staticmethod
    def extract_file_text(filepath: str, filename: str) -> str:
        """Extract text from various file formats including OCR for scans."""
        ext = filename.rsplit(".", 1)[1].lower() if "." in filename else ""
        text = ""

        try:
            if ext == "pdf" and PDF_AVAILABLE:
                reader = PdfReader(filepath)
                text = " ".join(page.extract_text() or "" for page in reader.pages)
                if not text.strip() and OCR_AVAILABLE:
                    images = convert_from_path(filepath)
                    text = " ".join(pytesseract.image_to_string(img) for img in images)
            
            elif ext in {"docx", "doc"} and DOCX_AVAILABLE:
                doc = Document(filepath)
                text = " ".join(p.text for p in doc.paragraphs)
            
            elif ext in {"jpg", "jpeg", "png"} and OCR_AVAILABLE:
                text = pytesseract.image_to_string(Image.open(filepath))
            
            elif ext == "txt":
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    text = f.read()
        except Exception as e:
            print(f"Extraction error for {filename}: {e}")
        
        return text

    @staticmethod
    def extract_skills_from_text(text: str, skills: List[str]) -> Tuple[List[str], List[str]]:
        """Exact keyword matching for technical skills."""
        text_norm = clean_text(text)
        found, missing = [], []
        for s in skills:
            s_norm = clean_text(s)
            if s_norm and re.search(rf"\b{re.escape(s_norm)}\b", text_norm):
                found.append(s)
            else:
                missing.append(s)
        return found, missing

    @staticmethod
    def extract_entities_ner(text: str) -> Dict[str, List[str]]:
        """Extract entities using Spacy NER and custom tech-term scanner."""
        entities = {"PERSON": [], "ORG": [], "TECH_TERMS": []}
        if NER_AVAILABLE and nlp:
            doc = nlp(text[:5000])
            for ent in doc.ents:
                if ent.label_ in entities:
                    entities[ent.label_].append(ent.text)
        
        # Tech terms fallback/booster
        tech_list = ["python", "flask", "django", "react", "sql", "aws", "docker", "nlp", "bert"]
        text_lower = text.lower()
        for t in tech_list:
            if re.search(rf"\b{re.escape(t)}\b", text_lower):
                entities["TECH_TERMS"].append(t)
        return entities

    @staticmethod
    def compute_match(job_text: str, resume_text: str, skill_list: List[str], found_skills: List[str]) -> float:
        """Hybrid scoring: 30% Keyword, 35% Sqrt-TFIDF, 35% BERT Max-Aggregation."""
        if not resume_text.strip(): return 0.0
        
        # 1. Keyword (30%)
        kw_score = len(found_skills) / len(skill_list) if skill_list else 0.5
        
        # 2. TF-IDF with Sqrt-Scaling (35%)
        try:
            vec = TfidfVectorizer(stop_words="english", max_features=200)
            v = vec.fit_transform([job_text, resume_text])
            tfidf_raw = cosine_similarity(v[0:1], v[1:2])[0][0]
            tfidf_score = np.sqrt(tfidf_raw)
        except: tfidf_score = 0.3

        # 3. BERT with Max-Aggregation (35%)
        bert_score = 0.0
        bert_model = NLPModule.get_bert_model()
        if bert_model and skill_list:
            entities = NLPModule.extract_entities_ner(resume_text)
            resume_context = list(set(found_skills + entities.get("TECH_TERMS", [])))
            if not resume_context: resume_context = ["experience"]
            
            job_emb = bert_model.encode(skill_list)
            res_emb = bert_model.encode(resume_context)
            best_matches = [np.max(cosine_similarity([j], res_emb)[0]) for j in job_emb]
            bert_score = np.mean(best_matches) if best_matches else 0.0
        
        return float((kw_score * 0.3) + (tfidf_score * 0.35) + (bert_score * 0.35))

# Create NLP instance
nlp_module = NLPModule()

# Register routes
from routes import register_routes
register_routes(app, nlp_module)

if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    init_db()
    app.run(debug=True)