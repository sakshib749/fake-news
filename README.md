# Trustify - AI-Powered Fake News Detection

A production-ready web application that uses machine learning to detect fake news articles with high accuracy and transparent explanations.

## 🎯 Features

### Backend
- **ML Model**: TF-IDF + Logistic Regression trained on real and fake news datasets
- **Text Preprocessing**: Lowercase, punctuation removal, stopword elimination
- **Confidence Scoring**: Probability-based confidence metrics (0-100%)
- **Explainability**: Detailed reasoning for each prediction
- **REST API**: Clean JSON endpoints for predictions
- **Production Ready**: Error handling, input validation, health checks

### Frontend
- **Modern SaaS Design**: Glassmorphism, gradient backgrounds, smooth animations
- **Responsive UI**: Fully mobile-friendly with adaptive layouts
- **Dark Mode**: System preference detection + manual toggle
- **Real-time Feedback**: Character counter, loading animations, smooth transitions
- **Accessible**: ARIA labels, keyboard shortcuts (Ctrl/Cmd + Enter)
- **Performance**: Optimized animations, lazy loading, efficient event handling

### User Experience
- **Instant Analysis**: Get predictions in milliseconds
- **Clear Explanations**: Why the news was classified as real or fake
- **Visual Feedback**: Animated confidence circle, color-coded verdicts
- **Smooth Interactions**: Fade-in results, scroll-to-section, ripple effects

## 📋 Requirements

- Python 3.8+
- Modern web browser (Chrome, Firefox, Safari, Edge)

## 🚀 Installation & Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Prepare Data Files

Ensure you have:
- `True.csv` - Real news articles
- `Fake.csv` - Fake news articles

Both files should be in the project root directory.

### 3. Run the Application

```bash
python app.py
```

The application will:
1. Load and preprocess both CSV files
2. Train the ML model on startup
3. Start Flask server on `http://127.0.0.1:5000`

### 4. Access the Web Interface

Open your browser and navigate to:
```
http://localhost:5000
```

## 📁 Project Structure

```
Trustify/
├── app.py                      # Flask backend with ML model
├── requirements.txt            # Python dependencies
├── True.csv                    # Real news dataset
├── Fake.csv                    # Fake news dataset
├── model/                      # (Directory for future model persistence)
├── templates/
│   └── index.html             # Frontend HTML
└── static/
    ├── css/
    │   └── style.css          # Modern SaaS styling
    └── js/
        └── script.js          # Interactive features
```

## 🔌 API Endpoints

### POST /predict
Analyze an article for authenticity.

**Request:**
```json
{
    "text": "Your article text here..."
}
```

**Response (Success):**
```json
{
    "verdict": "REAL",
    "is_real": true,
    "confidence": 87.5,
    "reason": "This article shows characteristics of legitimate news reporting",
    "top_features": ["according", "reported", "announced"],
    "suspicious_phrases": [],
    "credibility_indicators": ["according - indicator of structured reporting"]
}
```

**Response (Error):**
```json
{
    "error": "Please enter at least 10 characters of text"
}
```

### GET /health
Check application health and model status.

**Response:**
```json
{
    "status": "ok",
    "model": "trained"
}
```

## 🧠 How It Works

### Model Training
1. Load real and fake news from CSV files
2. Preprocess text (lowercase, remove punctuation, stopwords)
3. Extract features using TF-IDF vectorization
4. Train Logistic Regression classifier
5. Store feature names for interpretation

### Prediction Process
1. Accept user input text
2. Preprocess the text identically to training
3. Vectorize using trained TF-IDF
4. Get prediction and probability from model
5. Identify top contributing features
6. Map features to human-readable explanations
7. Return verdict with confidence and reasoning

### Explainability
- **Red Flags**: Detects suspicious phrases common in misinformation
- **Credibility Indicators**: Identifies structured reporting patterns
- **Feature Importance**: Shows which keywords influenced the decision

## 🎨 Design Features

- **Animated Gradients**: Floating blurred background blobs
- **Glassmorphism**: Frosted glass effect on cards
- **Smooth Animations**: Fade-in, slide-up, scale-in transitions
- **Responsive Grid**: Adapts from mobile (1 col) to desktop (4 cols)
- **Dark Mode**: System preference detection with manual override
- **Accessibility**: Keyboard navigation, focus states, semantic HTML

## ⌨️ Keyboard Shortcuts

- `Ctrl/Cmd + Enter` - Analyze article when focused in text area
- `Tab` - Navigate through form elements
- `Space/Enter` - Activate buttons

## 🔐 Security & Privacy

- **No Data Storage**: Articles are analyzed in-memory only
- **No External Calls**: Everything runs locally
- **Input Validation**: XSS protection, character limits
- **Error Handling**: Graceful degradation, no sensitive info exposure

## 📊 Model Performance

The model is trained on:
- **Real Articles**: From True.csv
- **Fake Articles**: From Fake.csv
- **Features**: 5000 TF-IDF features with bigram support
- **Confidence**: 0-100% probability scores

Performance varies based on dataset size and quality.

## 🛠️ Customization

### Change Model Type
Edit `app.py` line with `Pipeline` to use different classifiers:
```python
from sklearn.ensemble import RandomForestClassifier
# Replace LogisticRegression with RandomForestClassifier()
```

### Adjust TF-IDF Parameters
In `load_and_train_model()` function:
```python
vectorizer = TfidfVectorizer(
    max_features=5000,      # Increase for more features
    ngram_range=(1, 2),     # Change to (1, 3) for trigrams
    max_df=0.95,            # Adjust frequency thresholds
    min_df=2
)
```

### Modify UI Colors
Edit CSS variables in `style.css`:
```css
:root {
    --primary: #6366f1;     /* Change primary color */
    --success: #10b981;     /* Change success color */
    --danger: #ef4444;      /* Change danger color */
}
```

## 📱 Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+
- Mobile browsers (iOS Safari, Chrome Mobile)

## 🐛 Troubleshooting

### Model Training Fails
- Ensure CSV files exist in project root
- Check file encoding (UTF-8 recommended)
- Verify CSV has 'text' or 'title' column

### Port 5000 Already in Use
```bash
# Use a different port
python -c "from app import app; app.run(port=5001)"
```

### NLTK Data Missing
The application automatically downloads required NLTK data on first run.

## 📈 Future Enhancements

- [ ] Model persistence (save/load trained weights)
- [ ] Batch processing for multiple articles
- [ ] API authentication and rate limiting
- [ ] Extended explanation with source suggestions
- [ ] Historical analysis dashboard
- [ ] Database integration for tracking
- [ ] Advanced model architectures (BERT, GPT)

## 📄 License

This project is provided as-is for educational and research purposes.

## 👤 About

Built as a production-ready fake news detection system combining machine learning expertise with modern web design principles.

---

**Version**: 1.0.0  
**Last Updated**: February 2026  
**Status**: Production Ready ✅
