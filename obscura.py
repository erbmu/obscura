import cv2
import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import DBSCAN
import google.generativeai as genai
from google.generativeai.types import HarmBlockThreshold,HarmCategory
import google
import time
import random
import os
import re
output_directory = './'
# Load the image

from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
def make_api_call(myfile_path):
# Generate content with the uploaded file and the provided prompt
    model = genai.GenerativeModel("gemini-1.5-pro")

    myfile = genai.upload_file(myfile_path)
    prompt = """
    Analyze the provided image for sensitive information (Faces, PII, Financial, Documents, etc.).
    Return a JSON object with the following structure:
    {
        "sensitive_found": boolean,
        "regions": [
            {
                "label": "string",
                "box_2d": [ymin, xmin, ymax, xmax] 
            }
        ],
        "description": "string"
    }
    Note: box_2d coordinates should be normalized to 0-1000 scale (ymin, xmin, ymax, xmax).
    If no sensitive information is found, set sensitive_found to false and regions to empty list.
    """
    
    response = model.generate_content(
        [myfile, prompt],
        generation_config={"response_mime_type": "application/json"}
    )
    return response


def blur_image(image_path):
    # Check if the image is loaded correctly


    image = cv2.imread(image_path)
    confidentiality_text = ""
    if image is None:
        print("Error: Image not loaded. Please check the file path.")
    else:
            try:
                response = make_api_call(myfile_path=image_path)
            except Exception as e:
                print(e)
                return "";
                
            if response is None:
                return "{}"
            return response.text

    return ""
if __name__ == "__main__":
    print(blur_image('./processed_files/2.png'))