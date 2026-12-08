import hashlib
import hmac
import os

from fastapi import HTTPException, status

from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCredentials


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310_000)
    return f"{salt.hex()}:{digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        salt_hex, digest_hex = encoded.split(":", 1)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 310_000)
        return hmac.compare_digest(digest, bytes.fromhex(digest_hex))
    except (ValueError, TypeError):
        return False


class UserService:
    def __init__(self):
        self.repository = UserRepository()

    async def signup(self, data: UserCredentials):
        existing = await self.repository.get_by_email(data.email)
        if existing is not None:
            raise HTTPException(status_code=409, detail="User already exists")
        await self.repository.create(data.email, hash_password(data.password))
        return {"message": "User successfully registered!"}

    async def signin(self, data: UserCredentials):
        existing = await self.repository.get_by_email(data.email)
        if existing is None or not verify_password(data.password, existing.password_hash):
            raise HTTPException(status_code=401, detail="Invalid email or password")
        return {"message": "User signed in successfully"}
