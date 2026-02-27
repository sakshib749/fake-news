"""
Trustify API Test Script
Test the /predict endpoint with sample articles
"""

import requests
import json
import time

# Configuration
API_URL = "http://127.0.0.1:5000/predict"
TIMEOUT = 10

# Test samples
TEST_SAMPLES = [
    {
        "name": "Obvious Fake News",
        "text": "BREAKING: Scientists have discovered a secret cure for all diseases using quantum computing and ancient crystals. This unprecedented breakthrough has been hidden from the public by major health organizations for decades.",
        "expected": "FAKE"
    },
    {
        "name": "Credible News Article",
        "text": "According to a study published in the Journal of Medicine, researchers have identified a new treatment approach for Type 2 diabetes. The research, conducted over five years with 10,000 participants, shows promising results with clinical trials now underway.",
        "expected": "REAL"
    },
    {
        "name": "Suspicious Claims",
        "text": "Shocking conspiracy revealed: Government officials are using chemtrails to control the population. This explosive discovery has been completely censored by mainstream media and tech companies.",
        "expected": "FAKE"
    },
    {
        "name": "Factual Technology News",
        "text": "Apple announced the new iPhone 15 Pro with improved camera system and faster processor. The device will be available for preorder next week at $999. Industry analysts predict strong sales based on early reviews.",
        "expected": "REAL"
    },
    {
        "name": "Mixed Content",
        "text": "The government reported a new economic policy that could affect small businesses. Some critics claim this is unprecedented, while others note it follows established procedures. The announcement comes as companies report quarterly earnings.",
        "expected": "REAL/BORDERLINE"
    }
]

def test_api():
    """Test the Trustify API"""
    print("=" * 70)
    print("TRUSTIFY API TEST SUITE")
    print("=" * 70)
    print()
    
    # Check health first
    try:
        health_response = requests.get("http://127.0.0.1:5000/health", timeout=TIMEOUT)
        health = health_response.json()
        print(f"✓ Server Status: {health['status']}")
        print(f"✓ Model Status: {health['model']}")
        print()
    except Exception as e:
        print(f"✗ Cannot connect to server: {e}")
        print("Make sure to run: python app.py")
        return
    
    # Run tests
    results = {
        "total": 0,
        "correct": 0,
        "incorrect": 0,
        "errors": 0
    }
    
    for idx, sample in enumerate(TEST_SAMPLES, 1):
        print(f"Test {idx}: {sample['name']}")
        print("-" * 70)
        print(f"Text: {sample['text'][:100]}...")
        print(f"Expected: {sample['expected']}")
        
        try:
            # Make API request
            start_time = time.time()
            response = requests.post(
                API_URL,
                json={"text": sample["text"]},
                timeout=TIMEOUT
            )
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                print(f"Result: {data['verdict']} (Confidence: {data['confidence']}%)")
                print(f"Reason: {data['reason'][:70]}...")
                
                if data.get('suspicious_phrases'):
                    print(f"Red Flags: {', '.join(data['suspicious_phrases'][:2])}")
                
                if data.get('credibility_indicators'):
                    print(f"Indicators: {', '.join(data['credibility_indicators'][:2])}")
                
                print(f"⏱️ Response Time: {elapsed:.2f}s")
                
                # Check if prediction matches expectation
                is_correct = False
                if sample['expected'] == "FAKE" and data['verdict'] == "FAKE":
                    is_correct = True
                elif sample['expected'] == "REAL" and data['verdict'] == "REAL":
                    is_correct = True
                elif sample['expected'] == "REAL/BORDERLINE" and data['verdict'] in ["REAL", "FAKE"]:
                    is_correct = True
                
                if is_correct:
                    print("✓ PASS")
                    results['correct'] += 1
                else:
                    print("⚠ UNEXPECTED RESULT")
                    results['incorrect'] += 1
                
                results['total'] += 1
                
            else:
                error = response.json() if response.text else "Unknown error"
                print(f"✗ Error: {error}")
                results['errors'] += 1
        
        except requests.exceptions.Timeout:
            print("✗ Request timed out")
            results['errors'] += 1
        except Exception as e:
            print(f"✗ Exception: {e}")
            results['errors'] += 1
        
        print()
    
    # Summary
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Total Tests: {results['total']}")
    print(f"Passed: {results['correct']}")
    print(f"Unexpected Results: {results['incorrect']}")
    print(f"Errors: {results['errors']}")
    
    if results['total'] > 0:
        accuracy = (results['correct'] / results['total']) * 100
        print(f"Success Rate: {accuracy:.1f}%")
    print()

def test_edge_cases():
    """Test edge cases and error handling"""
    print("=" * 70)
    print("EDGE CASE TESTS")
    print("=" * 70)
    print()
    
    edge_cases = [
        ("Empty text", ""),
        ("Too short", "Hi"),
        ("Only spaces", "     "),
        ("Very long text", "word " * 1500),  # > 5000 chars when repeated
    ]
    
    for name, text in edge_cases:
        print(f"Test: {name}")
        try:
            response = requests.post(
                API_URL,
                json={"text": text},
                timeout=TIMEOUT
            )
            
            if response.status_code != 200:
                error = response.json().get('error', 'Unknown error')
                print(f"✓ Correctly rejected: {error}")
            else:
                print(f"✓ Processed: {response.json()['verdict']}")
        
        except Exception as e:
            print(f"✗ Exception: {e}")
        
        print()

def test_performance():
    """Test API performance"""
    print("=" * 70)
    print("PERFORMANCE TEST")
    print("=" * 70)
    print()
    
    test_text = "Scientists announce breakthrough in medical research. The study examined over 10000 participants across multiple countries. Results have been peer reviewed and published in major journals. Experts believe this could impact treatment approaches significantly."
    
    # Warm up
    try:
        requests.post(API_URL, json={"text": test_text}, timeout=TIMEOUT)
    except:
        pass
    
    # Performance measurement
    times = []
    iterations = 3
    
    print(f"Running {iterations} iterations...")
    for i in range(iterations):
        try:
            start = time.time()
            response = requests.post(
                API_URL,
                json={"text": test_text},
                timeout=TIMEOUT
            )
            elapsed = time.time() - start
            times.append(elapsed)
            print(f"  Iteration {i+1}: {elapsed:.3f}s")
        except Exception as e:
            print(f"  Iteration {i+1}: Error - {e}")
    
    if times:
        print()
        print(f"Average Response Time: {sum(times)/len(times):.3f}s")
        print(f"Min: {min(times):.3f}s")
        print(f"Max: {max(times):.3f}s")
    print()

if __name__ == "__main__":
    test_api()
    test_edge_cases()
    test_performance()
    
    print("=" * 70)
    print("✓ Test suite completed!")
    print("=" * 70)
