from fastapi import FastAPI, Request,UploadFile, File
from fastapi.responses import FileResponse
import requests
import aiofiles
from obscura import blur_image
from response_sender import send_response
from embed_link import embed_link
import shutil
import os
import base64
from policy_engine import PolicyEngine
from steganalysis import detect_steganography

app = FastAPI()
policy_engine = PolicyEngine()

from dotenv import load_dotenv
import os

load_dotenv()

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
SLACK_USER_API_TOKEN = os.getenv("SLACK_USER_API_TOKEN")
channel_id = os.getenv("SLACK_CHANNEL_ID")
processed_event_ids = set()
@app.post("/slack/events")

async def slack_events(req: Request):
    body = await req.json()
    event_id = body.get("event_id")

    # Ignore the event if it has already been processed
    if event_id in processed_event_ids:
        return {"status": "event already processed"}

    # Mark event as processed
    processed_event_ids.add(event_id)

    # Continue processing event logic
    # Handle Slack's URL verification challenge
    if body.get("type") == "url_verification":
        return {"challenge": body.get("challenge")}

    # Handle file_shared event
    if body.get("event") and body["event"].get("type") == "file_shared":
        print("came here!")
        file_id = body["event"]["file_id"]
        
        # Call Slack API to get file information
        file_info_url = f"https://slack.com/api/files.info?file={file_id}"
        headers = {"Authorization": f"Bearer {SLACK_BOT_TOKEN}"}
        response = requests.get(file_info_url, headers=headers)
        file_info = response.json()
        print(file_info)
        # Check if the API call was successful
        if file_info.get("ok"):
            # Extract file URL
            file_url = file_info["file"]["url_private"]
            print(f"File URL: {file_url}")
            temp = channel_id
            # Download the file using the file URL
            file_downloaded = download_file_from_slack(file_url, file_info["file"]["name"])
            print("came here 2")
            if file_downloaded:
                print("SUCCESS")
                files = [
                ('image', ('image6.jpeg', open(f'./uploaded_files/{file_info["file"]["name"]}', 'rb'), 'image/jpeg'))
                ]
                # Run Steganalysis locally
                stego_score = detect_steganography(f'./uploaded_files/{file_info["file"]["name"]}')
                print(f"Stego Score: {stego_score}")

                url = "http://localhost:8080/upload-image-1/"
                response = requests.post(url, headers=headers, files=files)
                print(response)
                
                if response.status_code == 200:
                    resp_json = response.json()
                    analysis = resp_json.get("analysis", {})
                    processed_b64 = resp_json.get("processed_image_base64", "")
                    
                    sensitive_found = analysis.get("sensitive_found", False)
                    
                    # Evaluate Policy
                    action, reason = policy_engine.evaluate(stego_score, sensitive_found)
                    print(f"Policy Action: {action}, Reason: {reason}")
                    
                    # Determine which file to upload to Drive
                    if action == "SANITIZE":
                        # Save processed image
                        processed_path = f'./processed_files/sanitized_{file_info["file"]["name"]}'
                        with open(processed_path, "wb") as f:
                            f.write(base64.b64decode(processed_b64))
                        upload_path = processed_path
                        message_prefix = f"⚠️ **Security Alert**: {reason}. Here is a sanitized version:"
                    elif action == "QUARANTINE":
                        # Upload original (for evidence) but warn heavily
                        upload_path = f'./uploaded_files/{file_info["file"]["name"]}'
                        message_prefix = f"🚫 **BLOCKED**: {reason}. The file has been quarantined."
                    else: # ALLOW
                        upload_path = f'./uploaded_files/{file_info["file"]["name"]}'
                        message_prefix = "✅ Image is clean. Shareable link:"

                    # Upload to Drive
                    try:
                        embedded_link = embed_link(upload_path)
                        message_text = f"{message_prefix} {embedded_link}"
                    except Exception as e:
                        print(f"Drive upload failed: {e}")
                        message_text = f"{message_prefix} [Drive Upload Failed]"

                    # Send Slack Notification
                    target_channel = os.getenv("SLACK_ADMIN_CHANNEL_ID") if action == "QUARANTINE" else os.getenv("SLACK_CHANNEL_ID")
                    send_response(message_text=message_text, channel_id=target_channel)
                    
                    print("message sent successfully")

                    return {"status": "ok"}
                else:
                    print(f"Failed to upload image. Status code: {response.status_code}")
                    message_text ="Error processing image. Please try again."
                    send_response(message_text=message_text,channel_id=os.getenv("SLACK_ADMIN_CHANNEL_ID"))
                return {"status": "file downloaded successfully"}
            else:
                print("FAIL")
                return {"status": "file download failed"}, 500
        else:
            return {"status": "file info retrieval failed"}, 500

    return {"status": "ok"}

# Function to download the file from Slack
def download_file_from_slack(file_url: str, filename: str):
    headers = {"Authorization": f"Bearer {SLACK_BOT_TOKEN}"}
    try:
        # Request to download the file
        response = requests.get(file_url, headers=headers, stream=True)
        response.raise_for_status()

        # Save the file locally
        with open(f"./uploaded_files/{filename}", "wb") as out_file:
            for chunk in response.iter_content(chunk_size=8192):  # Write the file in chunks to avoid memory overload
                out_file.write(chunk)

        print(f"File saved: {filename}")
        return True
    except Exception as e:
        print(f"Error downloading file: {e}")
        return False

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)


