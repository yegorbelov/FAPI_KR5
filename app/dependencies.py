from fastapi import Depends, Header, HTTPException

from app.schemas import User
from app.storage import TaskStorage, storage


def get_storage() -> TaskStorage:
    return storage


async def get_current_user(
    x_user_id: str | None = Header(None, alias="X-User-Id"),
    x_user_role: str | None = Header("user", alias="X-User-Role"),
) -> User:
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    try:
        user_id = int(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return User(id=user_id, role=x_user_role or "user")


async def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")
    return user
