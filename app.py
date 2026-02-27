from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from nltk.corpus import stopwords
import nltk
import warnings
import os
import sys
import requests
from bs4 import BeautifulSoup
import urllib.parse

# Handle emoji encoding on Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

warnings.filterwarnings('ignore')

# Download stopwords
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

app = Flask(__name__)

# Global variables for model and vectorizer
model = None
vectorizer = None
feature_names = None

def preprocess_text(text):
    """Preprocess text: lowercase, remove punctuation, remove stopwords"""
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    
    try:
        stop_words = set(stopwords.words('english'))
        text = ' '.join([word for word in text.split() if word not in stop_words])
    except:
        pass
    
    return text

def load_and_train_model():
    """Load CSV files, train the model"""
    global model, vectorizer, feature_names
    
    try:
        # Load CSV files with sampling for faster training
        real_df = pd.read_csv('True.csv', nrows=5000)
        fake_df = pd.read_csv('Fake.csv', nrows=5000)
        
        print(f"✓ Loaded Real: {len(real_df)}, Fake: {len(fake_df)}")
        
        # Ensure 'text' or 'title' column exists
        if 'text' in real_df.columns:
            real_text = real_df['text'].dropna()
        elif 'title' in real_df.columns:
            real_text = real_df['title'].dropna()
        else:
            real_text = real_df.iloc[:, 1].dropna() if real_df.shape[1] > 1 else real_df.iloc[:, 0].dropna()
        
        if 'text' in fake_df.columns:
            fake_text = fake_df['text'].dropna()
        elif 'title' in fake_df.columns:
            fake_text = fake_df['title'].dropna()
        else:
            fake_text = fake_df.iloc[:, 1].dropna() if fake_df.shape[1] > 1 else fake_df.iloc[:, 0].dropna()
        
        # Combine datasets with labels
        X = pd.concat([real_text, fake_text], ignore_index=True)
        y = np.concatenate([np.ones(len(real_text)), np.zeros(len(fake_text))])
        
        print("📝 Preprocessing text...")
        # Preprocess text
        X = X.astype(str).apply(preprocess_text)
        X = X[X.str.len() > 0]  # Remove empty strings
        y = y[:len(X)]
        
        print("🔧 Building model...")
        # Create pipeline with optimized TF-IDF and Logistic Regression
        vectorizer = TfidfVectorizer(
            max_features=3000, 
            ngram_range=(1, 2), 
            max_df=0.95, 
            min_df=2,
            lowercase=True,
            stop_words='english'
        )
        model = Pipeline([
            ('tfidf', vectorizer),
            ('classifier', LogisticRegression(max_iter=500, random_state=42, solver='lbfgs'))
        ])
        
        print("⚙️ Training model...")
        # Train model
        model.fit(X, y)
        
        # Get feature names for explanation
        feature_names = vectorizer.get_feature_names_out()
        
        print("✓ Model trained successfully!")
        return True
        
    except Exception as e:
        print(f"✗ Error training model: {e}")
        import traceback
        traceback.print_exc()
        return False

def get_top_features(text, is_fake, n=5):
    """Get top contributing features for the prediction"""
    try:
        text = preprocess_text(text)
        X_vec = vectorizer.transform([text])
        
        # Get coefficients from logistic regression
        coefficients = model.named_steps['classifier'].coef_[0]
        
        # Get feature indices with highest absolute contribution
        feature_indices = X_vec.nonzero()[1]
        
        if len(feature_indices) == 0:
            return []
        
        contributions = []
        for idx in feature_indices:
            feature_name = feature_names[idx]
            coef_value = coefficients[idx]
            contributions.append((feature_name, abs(coef_value), coef_value))
        
        # Sort by absolute contribution
        contributions.sort(key=lambda x: x[1], reverse=True)
        top_features = contributions[:n]
        
        # Prepare explanation based on top features and prediction
        suspicious_phrases = []
        credibility_indicators = []
        
        # Common fake news indicators
        fake_indicators = ['fake', 'hoax', 'conspiracy', 'allegedly', 'rumor', 'unverified',
                          'unprecedented', 'explosive', 'shocking', 'scandal', 'bombshell',
                          'coverup', 'destroyed', 'blasts', 'slams', 'propaganda']
        
        # Common real news indicators
        real_indicators = ['according', 'reported', 'announced', 'confirmed', 'official',
                          'statement', 'spokesperson', 'investigation', 'study', 'research',
                          'found', 'discovered', 'evidence', 'data', 'statistics']
        
        for feature, _, coef in top_features:
            if is_fake and any(fake_ind in feature for fake_ind in fake_indicators):
                suspicious_phrases.append(f"'{feature}' - common in unreliable sources")
            elif not is_fake and any(real_ind in feature for real_ind in real_indicators):
                credibility_indicators.append(f"'{feature}' - indicator of structured reporting")
        
        return {
            'top_features': [f[0] for f in top_features[:3]],
            'suspicious_phrases': suspicious_phrases[:3] if suspicious_phrases else [],
            'credibility_indicators': credibility_indicators[:3] if credibility_indicators else []
        }
    except:
        return {
            'top_features': [],
            'suspicious_phrases': [],
            'credibility_indicators': []
        }

def fetch_article_content(url):
    """Fetch and extract text content from a URL"""
    try:
        # Set headers to mimic a browser
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        # Make request with timeout
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        # Parse HTML content
        soup = BeautifulSoup(response.content, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Try to find main content (common article selectors)
        content_selectors = [
            'article',
            '[class*="content"]',
            '[class*="article"]',
            '[class*="post"]',
            '[class*="entry"]',
            'main',
            '.main-content',
            '#main-content',
            '.article-content',
            '.post-content'
        ]

        content = None
        for selector in content_selectors:
            content = soup.select_one(selector)
            if content:
                break

        # If no specific content found, use body
        if not content:
            content = soup.body or soup

        # Extract text and clean it up
        text = content.get_text(separator=' ', strip=True)

        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text).strip()

        # Remove very short content
        if len(text) < 100:
            return ""

        return text

    except Exception as e:
        print(f"Error fetching URL content: {e}")
        return ""

@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html', cache_bust='v6')

@app.route('/predict', methods=['POST'])
def predict():
    """Predict if article is real or fake"""
    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        
        if not text or len(text) < 10:
            return jsonify({
                'error': 'Please enter at least 10 characters of text'
            }), 400
        
        if model is None:
            return jsonify({
                'error': 'Model not trained. Please restart the application.'
            }), 500
        
        # Preprocess and predict
        processed_text = preprocess_text(text)
        
        # Get prediction and probability
        prediction = int(model.predict([processed_text])[0])
        probability = [float(p) for p in model.predict_proba([processed_text])[0]]
        
        is_real = prediction == 1
        confidence = max(probability) * 100
        
        # Get explanation
        explanation = get_top_features(text, not is_real)
        
        # Build detailed explanation
        if is_real:
            verdict = 'REAL'
            reason = 'This article shows characteristics of legitimate news reporting'
        else:
            verdict = 'FAKE'
            reason = 'This article contains indicators commonly found in misinformation'
        
        return jsonify({
            'verdict': verdict,
            'is_real': bool(is_real),
            'confidence': round(confidence, 1),
            'reason': reason,
            'top_features': explanation.get('top_features', []),
            'suspicious_phrases': explanation.get('suspicious_phrases', []),
            'credibility_indicators': explanation.get('credibility_indicators', [])
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Prediction error: {str(e)}'
        }), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'model': 'trained' if model is not None else 'not_trained'}), 200

@app.route('/fetch_url', methods=['POST'])
def fetch_url():
    """Fetch content from URL"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()

        if not url:
            return jsonify({
                'error': 'URL is required'
            }), 400

        # Basic URL validation
        try:
            parsed_url = urllib.parse.urlparse(url)
            if not parsed_url.scheme or not parsed_url.netloc:
                return jsonify({
                    'error': 'Invalid URL format'
                }), 400
        except:
            return jsonify({
                'error': 'Invalid URL format'
            }), 400

        # Fetch content
        content = fetch_article_content(url)

        if not content:
            return jsonify({
                'error': 'Could not extract content from the URL'
            }), 400

        return jsonify({
            'content': content
        }), 200

    except Exception as e:
        return jsonify({
            'error': f'Error fetching URL: {str(e)}'
        }), 500

if __name__ == '__main__':
    print("🚀 Starting Trustify - Fake News Detection System")
    print("📊 Training model on startup...")
    
    if load_and_train_model():
        print("🎯 Model ready! Starting Flask server...")
        app.run(debug=False, host='127.0.0.1', port=5000)
    else:
        print("❌ Failed to train model. Check CSV files.")
