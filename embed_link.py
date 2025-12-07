import os
import io
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# Path to your credentials file
def embed_link(image_path):
    CREDENTIALS_FILE = './credentials.json'  # Replace with your path
    # Authenticate and create the Drive API client
    def authenticate_gdrive():
        creds = service_account.Credentials.from_service_account_file(
            CREDENTIALS_FILE,
            scopes=['https://www.googleapis.com/auth/drive.file']
        )
        return build('drive', 'v3', credentials=creds)

    # Upload an image to Google Drive and get the shareable link
    def upload_image_to_drive(file_path):
        service = authenticate_gdrive()

        # Prepare the image for upload
        file_metadata = {
            'name': os.path.basename(file_path),  # Get the file name
            'mimeType': 'image/jpeg'  # Change if the file is of a different type
        }

        media = MediaFileUpload(file_path, mimetype='image/jpeg')

        # Upload the file
        file = service.files().create(body=file_metadata, media_body=media, fields='id').execute()
        file_id = file.get('id')
        print(f'File ID: {file_id} uploaded successfully.')

        # Step 2: Set file permissions to make it shareable
        permission = {
            'type': 'anyone',
            'role': 'reader',
        }
        service.permissions().create(fileId=file_id, body=permission).execute()

        # Step 3: Get the shareable link
        file_link = f'https://drive.google.com/file/d/{file_id}/view'
        print(f'Shareable Link: {file_link}')
        return file_link

    # Replace with your image file path

    return upload_image_to_drive(image_path)
    