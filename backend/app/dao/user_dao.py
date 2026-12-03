from sqlalchemy import select

from app.dao.base_dao import BaseDAO
from app.models import User


class UserDAO(BaseDAO[User]):
    model = User

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def get_or_create(self, email: str) -> User:
        user = self.get_by_email(email)
        if user is None:
            user = self.add(User(email=email))
        return user
