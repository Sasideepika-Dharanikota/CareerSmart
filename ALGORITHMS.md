# CareerSmart - AI Resume Matching with BERT, TF-IDF, and NER

## 🎯 Advanced NLP Algorithms Implemented

### 1. **KEYWORD EXTRACTION (40% weight)**
- **Algorithm**: Exact keyword matching with word boundaries
- **How it works**: Extracts skills from job posting as keywords, searches resume for exact matches
- **Formula**: `(Skills Found / Total Skills Required) × 100`
- **Example**: 
  - Job requires: Python, Flask, SQL, NLP (4 skills)
  - Resume has: Python, Flask (2 found)
  - Keyword score: 2/4 = 50%

### 2. **TF-IDF (Term Frequency-Inverse Document Frequency) (35% weight)**
- **Algorithm**: scikit-learn's TfidfVectorizer + Cosine Similarity
- **How it works**: Converts job description and resume to TF-IDF vectors, measures document similarity
- **Why**: Captures overall semantic relevance beyond just keyword matching
- **Output**: Similarity score 0-1, converted to percentage
- **Example**: A resume discussing similar concepts scores high even with different wording

### 3. **BERT (Bidirectional Encoder Representations from Transformers) (25% weight)**
- **Algorithm**: sentence-transformers (all-MiniLM-L6-v2 model)
- **How it works**: 
  1. Converts job skills and found skills to semantic embeddings (768-dimensional vectors)
  2. Computes cosine similarity between embeddings
  3. Captures semantic meaning (e.g., "Python" and "Python3" are similar)
- **Advantage**: Deep contextual understanding beyond exact string matching
- **Example**: 
  - "Python" in job matches "Python programming" in resume
  - "Machine Learning" matches "ML" or "Deep Learning"
- **Output**: Semantic similarity 0-1

### 4. **NER - Named Entity Recognition (Spacy) - Bonus Feature**
- **Algorithm**: Spacy's pre-trained en_core_web_sm model
- **Extracts**:
  - **PERSON**: Names of candidates
  - **ORG**: Company/organization names
  - **GPE**: Locations (cities, countries)
  - **PRODUCT**: Tools and technologies
  - **DATE**: Work dates, experience duration
  - **TECH_TERMS**: Technical keywords
- **Usage**: Enhanced AI feedback with extracted insights
- **Example**: Identifies companies worked at, tools used, locations

---

## 📊 Combined Scoring Formula

```
Final Match Score = 
    (Keyword Match × 0.40) + 
    (TF-IDF Sim × 0.35) + 
    (BERT Sem Sim × 0.25)
```

### Scoring Example:

**Job**: Senior Python Developer  
**Required Skills**: Python, Flask, SQL, Docker

**Resume**: 
- Has: Python, Flask (missing: SQL, Docker)
- Overall content relevant to backend development

**Calculation**:
- Keyword Match: 2/4 = 50% → contributes 0.50 × 0.40 = **20%**
- TF-IDF Similarity: 0.58 → contributes 0.58 × 0.35 = **20.3%**
- BERT Similarity: 0.65 → contributes 0.65 × 0.25 = **16.25%**

**FINAL SCORE: ~56.55%**

---

## 🚀 Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Download NLP Models
```bash
python setup_nlp_models.py
```

This downloads:
- **BERT Model**: all-MiniLM-L6-v2 (~80MB)
- **Spacy NER**: en_core_web_sm (~50MB)

### 3. Run the Application
```bash
python app.py
```

Open: `http://127.0.0.1:5000`

---

## 💡 How It Works - Step by Step

### When Recruiter Clicks "Analyze & Rank":

1. **Extract Resume Text**
   - Uses PyPDF2 to extract text from PDF
   
2. **Extract Skills**
   - Keywords from job skills field are identified
   - Each keyword searched in resume using regex word boundaries
   
3. **Extract Entities (NER)**
   - Spacy identifies companies, locations, tech terms
   - Used for enhanced feedback
   
4. **Calculate Similarity Scores**
   - **TF-IDF**: Convert texts to vectors, compute cosine similarity
   - **BERT**: Generate embeddings, compute semantic similarity
   
5. **Combine Scores**
   - Weighted average of all three algorithms
   - Final score = 0-100%
   
6. **Generate AI Feedback**
   - Shows found skills, missing skills
   - Provides NER-based insights (companies, tools)
   - Personalized improvement suggestions

---

## 📈 Advantages of Multi-Algorithm Approach

| Algorithm | Advantage | Disadvantage |
|-----------|-----------|--------------|
| **Keyword Extraction** | Fast, deterministic, interpretable | Misses synonyms, no context |
| **TF-IDF** | Document-level relevance | Statistical, misses semantic meaning |
| **BERT** | Semantic understanding, handles synonyms | Slower, requires GPU for speed, black box |

**Combined**: Gets benefits of all three while mitigating weaknesses!

---

## 🔧 Customization

### Adjust Algorithm Weights

In `app.py`, modify the `compute_match()` function:

```python
# Current weights
combined_score = (keyword_match_percent * 0.40) + \
                 (tfidf_similarity * 0.35) + \
                 (bert_similarity * 0.25)

# Example: Prioritize keywords more
combined_score = (keyword_match_percent * 0.60) + \
                 (tfidf_similarity * 0.25) + \
                 (bert_similarity * 0.15)
```

### Add More NER Entities

Edit `extract_entities_ner()` to track additional entity types or tech keywords.

---

## 📝 Resume Matching Example

**Job Posting:**
```
Title: Python Backend Engineer
Skills: Python, Django, PostgreSQL, Docker, Redis, AWS
Description: Build scalable APIs...
```

**Resume Extract:**
```
"...5 years Python experience, Django framework expert,
worked with PostgreSQL and Docker in AWS environments..."
```

**Analysis Output:**
```
✅ Keywords Found (4/6):
   - Python ✓
   - Django ✓
   - PostgreSQL ✓
   - Docker ✓

❌ Keywords Missing (2/6):
   - Redis
   - AWS

📊 Algorithm Scores:
   - Keyword Match: 67%
   - TF-IDF: 0.72 → 72%
   - BERT: 0.78 → 78%

🎯 FINAL SCORE: 71.8%

💡 AI Feedback:
   "Strong match! You have 4/6 required skills. 
    Consider learning Redis and AWS to improve alignment.
    Your Django and PostgreSQL expertise aligns well 
    with our tech stack."
```

---

## ⚠️ Troubleshooting

### BERT not loading?
```bash
pip install sentence-transformers torch
python setup_nlp_models.py
```

### Spacy NER not working?
```bash
python -m spacy download en_core_web_sm
```

### Models not downloading?
- Check internet connection
- Run: `python setup_nlp_models.py`
- Check disk space (BERT + Spacy = ~130MB)

---

## 📚 References

- **BERT**: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2
- **TF-IDF**: https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf
- **Spacy NER**: https://spacy.io/usage/models
- **Sentence Transformers**: https://www.sbert.net/

---

**Last Updated**: January 2026  
**Version**: 2.0 (Multi-Algorithm Enhanced)
