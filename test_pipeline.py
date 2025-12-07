import os
import cv2
import numpy as np
import base64
import json
from main import app, process_image
from policy_engine import PolicyEngine
from steganalysis import detect_steganography

# Initialize Policy Engine
policy_engine = PolicyEngine()

def create_dummy_image(filename, sensitive=False, stego=False):
    """Creates a dummy image for testing."""
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    
    if stego:
        # Random noise -> High LSB variance (approx 0.5)
        noise = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
        img = noise
    else:
        # Solid color -> Zero LSB variance
        img[:] = 100
        
    cv2.imwrite(filename, img)
    return filename

def test_pipeline():
    print("--- Starting Pipeline Test ---")
    
    # 1. Test Steganography Detection
    print("\n[1] Testing Steganography Detection...")
    clean_img = create_dummy_image("test_clean.png", stego=False)
    stego_img = create_dummy_image("test_stego.png", stego=True)
    
    score_clean = detect_steganography(clean_img)
    score_stego = detect_steganography(stego_img)
    
    print(f"Clean Image Score: {score_clean}")
    print(f"Stego Image Score: {score_stego}")
    
    if score_stego > score_clean:
        print("✅ Steganalysis correctly identified higher variance in stego image.")
    else:
        print("⚠️ Steganalysis might need tuning.")

    # 2. Test Main Service (Content Analysis & Redaction)
    print("\n[2] Testing Main Service (Mocking Gemini)...")
    
    import main
    original_blur = main.blur_image
    
    def mock_blur_image(path):
        return json.dumps({
            "sensitive_found": True,
            "regions": [
                {"label": "Test", "box_2d": [0, 0, 500, 500]} 
            ],
            "description": "Mock sensitive data"
        })
    
    main.blur_image = mock_blur_image
    
    # Call process_image directly
    data = process_image(clean_img)
    
    if "analysis" in data and "processed_image_base64" in data:
        print("✅ Main service responded with valid data.")
        print("✅ Processed image returned.")
        
        # 3. Test Policy Engine
        print("\n[3] Testing Policy Engine...")
        sensitive_found = data["analysis"]["sensitive_found"]
        
        # Case 1: Sensitive + Clean Stego
        action, reason = policy_engine.evaluate(score_clean, sensitive_found)
        print(f"Case 1 (Sensitive, Clean): Action={action}, Reason={reason}")
        if action == "SANITIZE":
            print("✅ Correct Action: SANITIZE")
        else:
            print(f"❌ Incorrect Action: {action}")
            
        # Case 2: Clean + High Stego
        action, reason = policy_engine.evaluate(0.9, False)
        print(f"Case 2 (Clean, High Stego): Action={action}, Reason={reason}")
        if action == "QUARANTINE":
            print("✅ Correct Action: QUARANTINE")
        else:
            print(f"❌ Incorrect Action: {action}")
            
    else:
        print("❌ Main service failed to return expected keys.")
        print(data)

    # Restore
    main.blur_image = original_blur
    
    # Cleanup
    if os.path.exists("test_clean.png"): os.remove("test_clean.png")
    if os.path.exists("test_stego.png"): os.remove("test_stego.png")
    if os.path.exists("blurred_image.jpeg"): os.remove("blurred_image.jpeg")

if __name__ == "__main__":
    test_pipeline()
