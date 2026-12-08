from app.models.user import User


class UserRepository:
    async def get_by_email(self, email: str) -> User | None:
        return await User.find_one(User.email == email)

    async def create(self, email: str, password_hash: str) -> User:
        return await User(email=email, password_hash=password_hash).insert()
