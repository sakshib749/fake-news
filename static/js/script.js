// ============================================
// DOM Elements
// ============================================
let themeToggle, textInput, urlInput, charCount, analyzeBtn, errorMessage, errorText, resultsSection, loadingState, copyResultBtn, analyzeAnotherBtn, tabButtons, inputCards;

// Function to initialize all elements after DOM is ready
function initializeDOM() {
    themeToggle = document.getElementById('themeToggle');
    textInput = document.getElementById('textInput');
    urlInput = document.getElementById('urlInput');
    charCount = document.getElementById('charCount');
    analyzeBtn = document.getElementById('analyzeBtn');
    errorMessage = document.getElementById('errorMessage');
    errorText = document.getElementById('errorText');
    resultsSection = document.getElementById('resultsSection');
    loadingState = document.getElementById('loadingState');
    copyResultBtn = document.getElementById('copyResultBtn');
    analyzeAnotherBtn = document.getElementById('analyzeAnotherBtn');
    tabButtons = document.querySelectorAll('.tab-button');
    inputCards = document.querySelectorAll('.input-card');
}

// ============================================
// Initialize
// ============================================
document.addEventListener('DOMContentLoaded', () => {
    // Initialize DOM elements
    initializeDOM();
    
    // Check if all elements loaded
    if (!analyzeBtn) {
        console.error('Failed to load DOM elements');
        return;
    }

    // ============================================
    // Dark Mode Toggle
    // ============================================
    const isDarkMode = localStorage.getItem('darkMode') === 'true';
    if (isDarkMode) {
        document.body.classList.add('dark-mode');
    }

    themeToggle.addEventListener('click', () => {
        document.body.classList.toggle('dark-mode');
        const isDark = document.body.classList.contains('dark-mode');
        localStorage.setItem('darkMode', isDark);
    });

    // ============================================
    // Tab Switching
    // ============================================
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const tabName = button.dataset.tab;

            // Update buttons
            tabButtons.forEach(btn => btn.classList.remove('active'));
            button.classList.add('active');

            // Update cards
            inputCards.forEach(card => card.classList.remove('active'));
            document.getElementById(tabName + 'Card').classList.add('active');

            // Clear errors
            hideError();

            // Focus the appropriate input when switching tabs
            if (tabName === 'text') {
                textInput.focus();
            } else {
                urlInput.focus();
            }
        });
    });

    // Clicking on the input card focuses the inner input (improves mobile UX)
    inputCards.forEach(card => {
        card.addEventListener('click', (e) => {
            const activeTabName = document.querySelector('.tab-button.active').dataset.tab;
            if (activeTabName === 'text') {
                textInput.focus();
            } else {
                urlInput.focus();
            }
        });
    });

    // Route paste events to the active input to avoid pasted content landing in the wrong field
    document.addEventListener('paste', (e) => {
        try {
            const activeTabName = document.querySelector('.tab-button.active').dataset.tab;
            const pasteData = (e.clipboardData || window.clipboardData).getData('text');
            if (!pasteData) return; // nothing to do

            if (activeTabName === 'text') {
                // If the textarea isn't focused, prevent default paste and insert into it
                if (document.activeElement !== textInput) {
                    e.preventDefault();
                    const start = textInput.selectionStart || textInput.value.length;
                    const end = textInput.selectionEnd || start;
                    textInput.value = textInput.value.slice(0, start) + pasteData + textInput.value.slice(end);
                    charCount.textContent = textInput.value.length;
                    textInput.focus();
                    const pos = start + pasteData.length;
                    textInput.selectionStart = textInput.selectionEnd = pos;
                }
            } else {
                // URL tab: ensure paste goes into the url input
                if (document.activeElement !== urlInput) {
                    e.preventDefault();
                    urlInput.value = pasteData.trim();
                    urlInput.focus();
                }
            }
        } catch (err) {
            // swallow any paste routing errors to avoid breaking normal paste behavior
            console.debug('Paste routing error:', err);
        }
    });

    // ============================================
    // Character Counter
    // ============================================
    textInput.addEventListener('input', (e) => {
        const count = e.target.value.length;
        charCount.textContent = count;

        if (count > 10000) {
            textInput.value = textInput.value.substring(0, 10000);
            charCount.textContent = '10000';
        }
    });

    // ============================================
    // Error Handling
    // ============================================
    textInput.addEventListener('focus', hideError);
    urlInput.addEventListener('focus', hideError);

    // ============================================
    // Analyze Article Button Setup
    // ============================================
    if (analyzeBtn) {
        console.log('✓ Found analyzeBtn element:', analyzeBtn);
        console.log('✓ Button is disabled?', analyzeBtn.disabled);
        console.log('✓ Button click handler being attached...');
        
        analyzeBtn.onclick = null; // Clear any existing handlers
        
        const clickHandler = (e) => {
            console.log('🔴🔴🔴 BUTTON CLICKED - Handler fired! 🔴🔴🔴');
            e.preventDefault();
            e.stopPropagation();
            console.log('🔴 Event type:', e.type);
            console.log('🔴 Calling analyzeArticle()...');
            analyzeArticle();
            return false;
        };
        
        analyzeBtn.addEventListener('click', clickHandler, { capture: false, once: false, passive: false });
        analyzeBtn.onclick = clickHandler; // Also set as direct onclick
        console.log('✓ Click handler attached successfully');
        console.log('✓ analyzeBtn.onclick:', typeof analyzeBtn.onclick);
    } else {
        console.error('✗✗✗ analyzeBtn is NULL - DOM not loaded properly!');
    }

    // ============================================
    // Copy Result
    // ============================================
    copyResultBtn.addEventListener('click', () => {
        const verdict = document.getElementById('verdictBadge').textContent;
        const confidence = document.getElementById('confidenceValue').textContent;
        const reason = document.getElementById('verdictReason').textContent;

        const resultText = `Trustify Analysis Result:\n\nVerdict: ${verdict}\nConfidence: ${confidence}%\n\nReason: ${reason}`;

        navigator.clipboard.writeText(resultText).then(() => {
            const originalContent = copyResultBtn.innerHTML;
            copyResultBtn.innerHTML = '<span class="btn-icon">✅</span>Copied!';
            copyResultBtn.style.background = 'linear-gradient(135deg, #10b981, #059669)';

            setTimeout(() => {
                copyResultBtn.innerHTML = originalContent;
                copyResultBtn.style.background = '';
            }, 2000);
        }).catch(err => {
            console.error('Failed to copy:', err);
            showError('Failed to copy result');
        });
    });

    // ============================================
    // Analyze Another Article
    // ============================================
    analyzeAnotherBtn.addEventListener('click', () => {
        textInput.value = '';
        urlInput.value = '';
        charCount.textContent = '0';
        resultsSection.classList.add('hidden');
       hideError();
        
        // Reset to text tab
        tabButtons.forEach(btn => btn.classList.remove('active'));
        tabButtons[0].classList.add('active');
        inputCards.forEach(card => card.classList.remove('active'));
        document.getElementById('textCard').classList.add('active');
        
        textInput.focus();
        
        document.querySelector('.analysis-section').scrollIntoView({ behavior: 'smooth', block: 'center' });
    });

    // ============================================
    // Keyboard Shortcuts
    // ============================================
    document.addEventListener('keydown', (e) => {
        // Ctrl/Cmd + Enter to submit
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            if (document.activeElement === textInput || document.activeElement === urlInput) {
                analyzeArticle();
            }
        }
    });

    // Check API health
    fetch('/health')
        .then(res => res.json())
        .then(data => {
            console.log('✓ API Status:', data);
            if (data.model !== 'trained') {
                console.warn('⚠ Model is training...');
            }
        })
        .catch(err => console.error('✗ Health check failed:', err));

    // Prevent results section from showing on initial load
    resultsSection.classList.add('hidden');
    loadingState.classList.add('hidden');
    
    // Focus on text input
    textInput.focus();
});

// ============================================
// Utility Functions
// ============================================
function showError(message) {
    errorText.textContent = message;
    errorMessage.classList.remove('hidden');
}

function hideError() {
    errorMessage.classList.add('hidden');
}

// ============================================
// Analyze Article
// ============================================
async function analyzeArticle() {
    try {
        console.log('📌 analyzeArticle() STARTED');
        const activeTab = document.querySelector('.tab-button.active').dataset.tab;
        console.log('📌 Active tab:', activeTab);
        let text = '';
        let source = '';

        // Get input based on active tab
        if (activeTab === 'text') {
            text = textInput.value.trim();
            source = 'text';
            console.log('📌 Text input value length:', text.length);

            if (!text) {
                console.log('📌 No text entered');
                showError('Please enter some text to analyze');
                return;
            }

            if (text.length < 20) {
                console.log('📌 Text too short:', text.length, '< 20');
                showError('Please enter at least 20 characters');
                return;
            }
    } else {
        const url = urlInput.value.trim();
        source = 'url';

        if (!url) {
            showError('Please enter a URL to analyze');
            return;
        }

        // Validate URL
        try {
            new URL(url);
        } catch {
            showError('Please enter a valid URL (starting with http:// or https://)');
            return;
        }

        // Fetch content from URL
        try {
            const response = await fetchURL(url);
            text = response;
            
            if (!text || text.length < 20) {
                showError('Could not extract enough content from the URL. Try another article.');
                return;
            }
        } catch (error) {
            showError('Failed to fetch URL: ' + error.message);
            return;
        }
    }

        console.log('📌 Input validation passed, text length:', text.length);

        // Show loading state
        hideError();
        resultsSection.classList.remove('hidden');
        loadingState.classList.remove('hidden');
        
        // Disable button
        analyzeBtn.disabled = true;
        const btnText = document.querySelector('.btn-text');
        const btnLoader = document.querySelector('.btn-loader');
        console.log('📌 Button elements found:', { btnText, btnLoader });
        if (btnText) btnText.classList.add('hidden');
        if (btnLoader) btnLoader.classList.remove('hidden');

        console.log('📌 Sending API request to /predict...');
        // Call API
        const response = await fetch('/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text })
        });

        if (!response.ok) {
            const errorData = await response.json();
            console.error('📌 API error response:', errorData);
            throw new Error(errorData.error || 'Analysis failed');
        }

        const data = await response.json();
        console.log('🟢 API response received:', data);
        
        // Hide loading
        loadingState.classList.add('hidden');
        
        // Display results with animation
        displayResults(data);
        
        // Scroll to results
        setTimeout(() => {
            resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 300);

    } catch (outerError) {
        console.error('🔴 Error in analyzeArticle:', outerError);
        console.error('🔴 Error stack:', outerError.stack);
        loadingState.classList.add('hidden');
        showError('Error: ' + outerError.message);
    } finally {
        // Re-enable button
        analyzeBtn.disabled = false;
        const btnText = document.querySelector('.btn-text');
        const btnLoader = document.querySelector('.btn-loader');
        if (btnText) btnText.classList.remove('hidden');
        if (btnLoader) btnLoader.classList.add('hidden');
        console.log('📌 Button re-enabled');
    }
}

// ============================================
// Display Results
// ============================================
function displayResults(data) {
    try {
        console.log('📌 displayResults() called with data:', data);
        const { verdict, is_real, confidence, reason, top_features, suspicious_phrases, credibility_indicators } = data;

        // Update verdict badge
        const verdictBadge = document.getElementById('verdictBadge');
        if (verdictBadge) {
            verdictBadge.textContent = verdict;
            verdictBadge.className = 'verdict-badge';
            if (!is_real) verdictBadge.classList.add('fake');
            console.log('📌 Verdict badge updated:', verdict);
        }

        // Update icon
        const verdictIcon = document.getElementById('verdictIcon');
        if (verdictIcon) {
            verdictIcon.textContent = is_real ? '✅' : '❌';
            console.log('📌 Verdict icon updated');
        }

        // Animate confidence
        console.log('📌 Starting confidence animation:', confidence);
        animateConfidenceCircle(confidence, is_real);

        // Update reason
        const verdictReasonElem = document.getElementById('verdictReason');
        if (verdictReasonElem) {
            verdictReasonElem.textContent = reason;
            console.log('📌 Verdict reason updated');
        }

        // Update explanation
        console.log('📌 Updating explanation sections');
        updateExplanation(top_features, suspicious_phrases, credibility_indicators, is_real);
        
        console.log('✅ displayResults completed successfully');
    } catch (displayError) {
        console.error('🔴 Error in displayResults:', displayError);
        throw displayError;
    }
}

// ============================================
// Animate Confidence Circle
// ============================================
function animateConfidenceCircle(confidence, is_real) {
    const confidenceValue = document.getElementById('confidenceValue');
    const confidenceRing = document.getElementById('confidenceRing');

    // Set color
    confidenceRing.style.stroke = is_real ? '#10b981' : '#ef4444';

    // Animate from 0 to confidence
    let current = 0;
    const target = confidence;
    const duration = 1500;
    const steps = 60;
    const increment = target / steps;
    let stepCount = 0;

    const timer = setInterval(() => {
        current += increment;
        stepCount++;

        if (stepCount >= steps) {
            current = target;
            clearInterval(timer);
        }

        confidenceValue.textContent = Math.round(current);

        // Update circle stroke
        const circumference = 2 * Math.PI * 54;
        const offset = circumference - (current / 100) * circumference;
        confidenceRing.style.strokeDashoffset = offset;
    }, duration / steps);
}

// ============================================
// Update Explanation Sections
// ============================================
function updateExplanation(top_features, suspicious_phrases, credibility_indicators, is_real) {
    const topFeaturesSection = document.getElementById('topFeatures');
    const featuresList = document.getElementById('featuresList');
    const suspiciousSection = document.getElementById('suspiciousPhrases');
    const suspiciousList = document.getElementById('suspiciousList');
    const credibilitySection = document.getElementById('credibilityIndicators');
    const credibilityList = document.getElementById('credibilityList');

    // Top Features
    if (top_features && top_features.length > 0) {
        featuresList.innerHTML = top_features
            .map(feature => `<li class="fade-in">${escapeHtml(feature)}</li>`)
            .join('');
        topFeaturesSection.classList.remove('hidden');
    } else {
        topFeaturesSection.classList.add('hidden');
    }

    // Suspicious Phrases (for fake news)
    if (!is_real && suspicious_phrases && suspicious_phrases.length > 0) {
        suspiciousList.innerHTML = suspicious_phrases
            .map(phrase => `<li class="fade-in">${escapeHtml(phrase)}</li>`)
            .join('');
        suspiciousSection.classList.remove('hidden');
    } else {
        suspiciousSection.classList.add('hidden');
    }

    // Credibility Indicators (for real news)
    if (is_real && credibility_indicators && credibility_indicators.length > 0) {
        credibilityList.innerHTML = credibility_indicators
            .map(indicator => `<li class="fade-in">${escapeHtml(indicator)}</li>`)
            .join('');
        credibilitySection.classList.remove('hidden');
    } else {
        credibilitySection.classList.add('hidden');
    }
}

// ============================================
// Fetch URL Content
// ============================================
async function fetchURL(url) {
    try {
        console.log('📌 fetchURL called with URL:', url);
        const response = await fetch('/fetch_url', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: url })
        });

        if (!response.ok) {
            const errorData = await response.json();
            console.error('📌 fetch_url API error:', errorData);
            throw new Error(errorData.error || 'Failed to fetch URL');
        }

        const data = await response.json();
        console.log('📌 URL content fetched successfully, length:', data.content?.length);
        return data.content;
    } catch (error) {
        console.error('🔴 fetchURL error:', error);
        throw error;
    }
}

// ============================================
// Utility Functions
// ============================================
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}