class PolicyEngine:
    def __init__(self, stego_threshold=0.8):
        self.stego_threshold = stego_threshold

    def evaluate(self, stego_score, sensitive_found):
        """
        Evaluates the image based on steganalysis score and content analysis.
        Returns an action: 'ALLOW', 'QUARANTINE', 'SANITIZE', or 'ALERT'.
        """
        if stego_score > self.stego_threshold:
            return "QUARANTINE", f"Potential Steganography Detected (Score: {stego_score:.2f})"
        
        if sensitive_found:
            return "SANITIZE", "Sensitive Content Detected"
            
        return "ALLOW", "Clean"
