from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.core.security import read_access_token
from app.modules.users.models import User

bearer = HTTPBearer(auto_error=False)


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: Session = Depends(get_session),
) -> User:
    user_id = read_access_token(credentials.credentials) if credentials else None
    user = session.get(User, user_id) if user_id else None
    if not user:
        raise HTTPException(401, "Não autenticado", {"WWW-Authenticate": "Bearer"})
    return user
