import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
    
    UUID = os.getenv("UUID", "")
    URL = os.getenv("URL", "http://localhost:5000")
    GRPC_ADDRESS = os.getenv("GRPC_ADDRESS", "localhost:10085")