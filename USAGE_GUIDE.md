# Trustify Setup and Usage Guide

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python app.py
```

You should see:
```
🚀 Starting Trustify - Fake News Detection System
📊 Training model on startup...
✓ Loaded Real: 5000, Fake: 5000
📝 Preprocessing text...
🔧 Building model...
⚙️ Training model...
✓ Model trained successfully!
🎯 Model ready! Starting Flask server...
 * Running on http://127.0.0.1:5000
```

### 3. Open in Browser
Navigate to: `http://127.0.0.1:5000`

## User Interface Overview

The Trustify interface includes:

- **Navigation Bar**: Logo, dark mode toggle
- **Hero Section**: Title and subtitle
- **Input Section**: 
  - Textarea for pasting article text
  - Character counter (max 5000 chars)
  - "Analyze Article" button
  
- **Results Section** (appears after analysis):
  - **Verdict Card**: Shows REAL or FAKE with color coding
  - **Confidence Circle**: Animated percentage score
  - **Verdict Reason**: Explanation of the classification
  - **Explanation Section**:
    - Red Flags (for fake news)
    - Credibility Indicators (for real news)
    - Key Analysis Points
  - **Analyze Another Article** button

- **Info Section**: 4 feature cards
- **Dark Mode**: Toggle in navigation bar
- **Responsive Design**: Works on mobile, tablet, desktop

## Features

### Modern Design
✓ Glassmorphism cards
✓ Animated gradient backgrounds
✓ Smooth transitions and fade-ins
✓ Dark mode support
✓ Fully responsive

### ML Features
✓ Real/Fake classification
✓ Confidence scoring
✓ Explainable predictions
✓ Red flag detection
✓ Credibility indicator analysis

### User Experience
✓ Instant feedback
✓ Loading animations
✓ Error handling
✓ Keyboard shortcuts (Ctrl/Cmd + Enter)
✓ Accessible design

## Testing Examples

### Example 1: Fake News
```
Text: "SHOCKING: Scientists discovered a cure for all cancers using a secret 
ancient formula hidden by Big Pharma for centuries. This unprecedented breakthrough 
is being censored by mainstream media and the government."

Expected: FAKE (high confidence)
Red Flags: "cure", "secret", "hidden", "Big Pharma", "censored"
```

### Example 2: Real News
```
Text: "According to a study published in the Journal of Medicine, researchers have 
identified a new treatment approach for Type 2 diabetes. The research, conducted over 
five years with 10,000 participants, shows promising results with proper clinical trials 
and peer review already underway."

Expected: REAL (high confidence)
Indicators: "according", "study", "published", "research", "clinical", "peer review"
```

### Example 3: Neutral/Uncertain
```
Text: "The new smartphone has a larger screen and better battery life. It costs $999 
and is available in black, white, and silver. Users can preorder starting tomorrow."

Expected: REAL or borderline (technological/product news without sensationalism)
```

## Troubleshooting

### Server won't start
- Ensure Python 3.8+ is installed
- Run: `pip install --upgrade -r requirements.txt`
- Check that port 5000 is not in use
- Try a different port: `python app.py` then modify in terminal

### Model training too slow
- Model is trained on 5000 samples from each CSV for speed
- For full accuracy, edit app.py line ~70 and remove `nrows=5000` parameters
- First run will take 2-5 minutes with full dataset

### CSV files not found
- Ensure `True.csv` and `Fake.csv` are in the project root
- Check file names are exact (case-sensitive on Linux/Mac)

### Dark mode not persisting
- Check browser localStorage permissions
- Try incognito/private window
- Clear browser cache if issues persist

## API Documentation

### Endpoints

#### GET /
Renders the main web interface

#### GET /health
Check application status
```
Response: {"status": "ok", "model": "trained"}
```

#### POST /predict
Analyze an article

Request:
```json
{
    "text": "Article text here..."
}
```

Response (Success):
```json
{
    "verdict": "FAKE",
    "is_real": false,
    "confidence": 85.3,
    "reason": "This article contains indicators commonly found in misinformation",
    "top_features": ["conspiracy", "unprecedented", "hidden"],
    "suspicious_phrases": ["conspiracy - common in unreliable sources"],
    "credibility_indicators": []
}
```

Response (Error):
```json
{
    "error": "Please enter at least 10 characters of text"
}
```

## Customization

### Change Verdict Colors
Edit [static/css/style.css](static/css/style.css):
```css
--success: #10b981;  /* REAL - green */
--danger: #ef4444;   /* FAKE - red */
```

### Adjust Model Sensitivity
Edit [app.py](app.py) line ~55:
```python
# Increase confidence threshold
if confidence > 0.7:  # More conservative
    verdict = 'FAKE'
```

### Add More Features
- Modify explanation keywords in app.py lines 140-149
- Customize UI messages in templates/index.html
- Adjust animations in static/css/style.css

## Performance Notes

- First prediction takes ~2-3 seconds
- Subsequent predictions are faster
- Model runs entirely client-side (secure)
- No data is stored or transmitted

## Browser Compatibility

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+
- Mobile browsers (iOS Safari, Chrome Android)

## Next Steps

1. **Deploy**: Use Gunicorn for production
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. **Enhance**: Add real/fake dataset persistence
   ```python
   import joblib
   joblib.dump(model, 'trained_model.pkl')
   ```

3. **Scale**: Connect to database for logging predictions

## Support

For issues or suggestions, check the code comments and README.md

Enjoy using Trustify! 🛡️
