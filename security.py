import hashlib
import os

from cryptography.fernet import Fernet
from dotenv import load_dotenv

load_dotenv()

encryption_key = os.getenv("ENCRYPTION_KEY")
if not encryption_key:
    raise ValueError("ENCRYPTION_KEY not found in environment variables")

cipher = Fernet(encryption_key)

def encrypt_token(token: str) -> str:
    return cipher.encrypt(token.encode()).decode()

def decrypt_token(encrypted_token: str) -> str:
    return cipher.decrypt(encrypted_token.encode()).decode()


def hash_session_token(token: str) -> str:
    """SHA-256 hex digest of a session token for storage at rest.

    The raw token only ever lives in the user's cookie; the database keeps
    this digest, so a database leak does not expose live sessions. A hex
    digest is 64 chars and fits the existing CHAR(64) column unchanged.
    """
    return hashlib.sha256(token.encode()).hexdigest()
