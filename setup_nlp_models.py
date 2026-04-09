#!/usr/bin/env python
"""
Setup script to download and install NLP models for BERT and Spacy.
This ensures all transformers and NER capabilities are available.

Run once: python setup_nlp_models.py
"""

import sys

print("=" * 70)
print("CareerSmart NLP Model Setup")
print("=" * 70)

# 1. Download BERT model
print("\n📥 Downloading BERT Sentence Transformer Model...")
print("   (all-MiniLM-L6-v2 - lightweight semantic embeddings)")
try:
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer('all-MiniLM-L6-v2')
    print("   ✅ BERT model downloaded successfully!")
except Exception as e:
    print(f"   ❌ Error downloading BERT: {e}")
    sys.exit(1)

# 2. Download Spacy NER model
print("\n📥 Downloading Spacy NER Model...")
print("   (en_core_web_sm - Named Entity Recognition)")
try:
    import spacy
    try:
        nlp = spacy.load("en_core_web_sm")
        print("   ✅ Spacy NER model already installed!")
    except OSError:
        print("   Installing en_core_web_sm...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
        print("   ✅ Spacy model downloaded successfully!")
except Exception as e:
    print(f"   ❌ Error setting up Spacy: {e}")
    sys.exit(1)

print("\n" + "=" * 70)
print("✅ All NLP models setup complete!")
print("=" * 70)
print("\n🎯 Your project now includes:")
print("   • KEYWORD EXTRACTION - Exact skill matching")
print("   • TF-IDF - Document similarity")
print("   • BERT - Semantic embeddings for context-aware matching")
print("   • NER - Entity extraction (companies, locations, skills)")
print("\n🚀 Ready to run: python app.py")
print("=" * 70)
