from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import current_user
from app.modules.auth.schemas import UserOut
from app.modules.users.models import User

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user
