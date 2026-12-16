import praw
import requests
import os
import cv2
import numpy as np
from dotenv import load_dotenv

def reddit_client():
    load_dotenv()
    keys = ("CLIENT_ID", "CLIENT_SECRET", "USER_AGENT")
    missing = [key for key in keys if not os.getenv(key)]
    if missing:
        raise SystemExit("Set these values in .env: " + ", ".join(missing))
    return praw.Reddit(**{key.lower(): os.environ[key] for key in keys})

POST_SEARCH_AMOUNT = 5  # Number of posts to search

# Function to create a directory if incase it doesnt exist 
def create_folder(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)

# Directories for saving and ignoring images
image_dir = "images"
ignore_dir = "ignore_images"

# Function to download and save image
def download_image(url, filepath):
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        content = response.content
    except requests.RequestException:
        print(f"Failed to download image from {url}")
        return False
    if not content or cv2.imdecode(np.frombuffer(content, dtype=np.uint8), cv2.IMREAD_COLOR) is None:
        return False
    with open(filepath, 'wb') as file:
        file.write(content)
    return True

# Function to check if image should be ignored
def should_ignore_image(image_path, ignore_dir):
    image = cv2.imread(image_path)
    for ignore_file in os.listdir(ignore_dir):
        ignore_image = cv2.imread(os.path.join(ignore_dir, ignore_file))
        if np.array_equal(image, ignore_image):
            return True
    return False

# Main function to scrape images
def scrape_subreddits():
    reddit = reddit_client()
    create_folder(image_dir)
    create_folder(ignore_dir)
    with open("sub_list.csv", "r") as file:
        subreddits = [line.strip() for line in file if line.strip()]

    for subreddit_name in subreddits:
        subreddit = reddit.subreddit(subreddit_name)
        print(f"Scraping subreddit: {subreddit_name}")

        for submission in subreddit.hot(limit=POST_SEARCH_AMOUNT):
            if submission.url.endswith(('.jpg', '.jpeg', '.png')):
                image_path = os.path.join(image_dir, f"{submission.id}.jpg")
                if not os.path.exists(image_path):
                    if download_image(submission.url, image_path) and should_ignore_image(image_path, ignore_dir):
                        print(f"Ignoring and deleting downloaded image: {image_path}")
                        os.remove(image_path)

if __name__ == '__main__':
    scrape_subreddits()
