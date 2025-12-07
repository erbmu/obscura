# main.py
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
import shutil
import os
import json
import cv2
import numpy as np
from obscura import blur_image
app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello, Google Cloud Run"}
UPLOAD_DIRECTORY = ""
@app.post("/upload-image-1/")
async def upload_image(image: UploadFile = File(...)):
    # Save the uploaded image to the designated directory
    image_path = os.path.join(UPLOAD_DIRECTORY, image.filename)
def process_image(image_path):
    response_text = blur_image(image_path)
    
    try:
        data = json.loads(response_text)
    except json.JSONDecodeError:
        print("Failed to decode JSON from Gemini response")
        data = {"sensitive_found": False}

    file_path = f'./blurred_image.jpeg'
    
    if data.get("sensitive_found"):
        # Load image for processing
        img = cv2.imread(image_path)
        if img is None:
             return {"error": "Image load failed"}
             
        h, w, _ = img.shape
        
        for region in data.get("regions", []):
            box = region.get("box_2d") # [ymin, xmin, ymax, xmax] normalized 0-1000
            if box:
                ymin, xmin, ymax, xmax = box
                # Convert to pixels
                y1 = int(ymin * h / 1000)
                x1 = int(xmin * w / 1000)
                y2 = int(ymax * h / 1000)
                x2 = int(xmax * w / 1000)
                
                # Apply blur
                roi = img[y1:y2, x1:x2]
                if roi.size > 0:
                    # Gaussian blur
                    roi = cv2.GaussianBlur(roi, (51, 51), 0)
                    img[y1:y2, x1:x2] = roi
        
        cv2.imwrite(file_path, img)
    else:
        # If no sensitive info, just copy the original
        shutil.copy(image_path, file_path)

    import base64
    
    # Encode processed image to base64
    if os.path.isfile(file_path):
        with open(file_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
            
        return {
            "analysis": data,
            "processed_image_base64": encoded_string
        }
    else:
        return {"error": "File processing failed."}

@app.post("/upload-image-1/")
async def upload_image(image: UploadFile = File(...)):
    # Save the uploaded image to the designated directory
    image_path = os.path.join(UPLOAD_DIRECTORY, image.filename)
    with open(image_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)
    
    return process_image(image_path)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)

