import requests

# Your Slack token (either user or bot)
from dotenv import load_dotenv
import os

load_dotenv()

# Your Slack token (either user or bot)
SLACK_API_TOKEN = os.getenv("SLACK_BOT_TOKEN")

# Set the channel ID where you want to upload the file
 # Replace with your actual channel ID

# Define the message you want to send
def send_response(message_text,channel_id):
    channel_id = channel_id
    # Step 1: Send the message to the channel
    response = requests.post(
        'https://slack.com/api/chat.postMessage',
        headers={
            'Authorization': f'Bearer {SLACK_API_TOKEN}',
            'Content-Type': 'application/json'
        },
        json={
            'channel': channel_id,
            'text': message_text
        }
    )

    # Check the response
    if response.status_code == 200:
        response_data = response.json()
        if response_data.get('ok'):
            print("Message sent successfully!")
        else:
            print("Failed to send message. Error:", response_data.get('error'))
    else:
        print("Failed to call chat.postMessage. Status code:", response.status_code)

