from pydantic import BaseModel, SecretStr

from app.entities.user import User


class UserUpdateDTO(BaseModel):
    user: User
    password: SecretStr | None
