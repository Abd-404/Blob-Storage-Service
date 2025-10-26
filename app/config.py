# config.py
from dotenv import load_dotenv
import os

load_dotenv()  # Load environment variables from .env file

SECRET_TOKEN = os.getenv("BLOB_API_TOKEN")
if not SECRET_TOKEN:
    raise Exception("BLOB_API_TOKEN not set in environment")
