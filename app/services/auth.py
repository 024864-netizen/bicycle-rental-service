
from app.core.security import hash_password, verify_password
from app.repos.user import UserRepo


DUMMY_PASSWORD_HASH = hash_password("dummy-password-never-used")


class AuthService:
    def __init__(self, repo: UserRepo):
        self.repo = repo

    async def register(self, email: str, password: str):
        existing = await self.repo.get_by_email(email)
        if existing:
            return None

        password_hash = hash_password(password)
        return await self.repo.create(email, password_hash)

    async def authenticate(self, email: str, password: str):
        user = await self.repo.get_by_email(email)

        if user is None:
            verify_password(password, DUMMY_PASSWORD_HASH)
            return None

        password_is_valid = verify_password(password, user.pw_hash)

        if not user.is_active or not password_is_valid:
            return None

        return user
