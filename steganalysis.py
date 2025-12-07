import cv2
import numpy as np
import os

def detect_steganography(image_path):
    """
    Analyzes an image for potential steganography using basic statistical methods.
    Returns a score between 0.0 and 1.0, where higher indicates more likely steganography.
    
    Current method: LSB (Least Significant Bit) Variance Analysis.
    High variance in LSBs often correlates with hidden data.
    """
    try:
        img = cv2.imread(image_path)
        if img is None:
            return 0.0
        
        # Extract LSBs
        lsb = img & 1
        
        # Calculate variance of LSBs
        # In natural images, LSBs are not purely random, but in stego images, they often are.
        # However, for a simple metric, we can look at the "density" or "entropy" of LSBs.
        # A simple heuristic: High average LSB value (closer to 0.5) and high variance might indicate noise/data.
        
        # Let's use a simple "smoothness" metric. 
        # Natural images have smooth LSB transitions. Hidden data is noise.
        # We calculate the difference between adjacent LSB pixels.
        
        lsb_diff_x = np.abs(np.diff(lsb, axis=1))
        lsb_diff_y = np.abs(np.diff(lsb, axis=0))
        
        # Calculate the average change. If it's close to 0.5, it's likely random noise (stego).
        # If it's lower, it's likely natural structure.
        
        avg_diff = (np.mean(lsb_diff_x) + np.mean(lsb_diff_y)) / 2.0
        
        # Normalize: 0.5 is max randomness (1.0 score), 0.0 is no change (0.0 score)
        # We map 0.0-0.5 to 0.0-1.0
        score = min(avg_diff * 2.0, 1.0)
        
        return float(score)
        
    except Exception as e:
        print(f"Error in steganalysis: {e}")
        return 0.0

if __name__ == "__main__":
    # Test
    print(detect_steganography("./processed_files/2.png"))
