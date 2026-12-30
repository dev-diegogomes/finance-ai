from fastapi import APIRouter, Cookie, Depends, Response
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_session
from app.modules.auth import service
from app.modules.auth.schemas import Login, Register, Token, UserOut

router = APIRouter(prefix="/api/auth", tags=["auth"])
COOKIE = "refresh_token"


def respond(response: Response, tokens: tuple[str, str]) -> Token:
    access, refresh = tokens
    settings = get_settings()
    response.set_cookie(
        COOKIE,
        refresh,
        max_age=settings.refresh_token_days * 86400,
        path="/api/auth",
        httponly=True,
        secure=settings.cookie_secure,
        samesite="strict",
    )
    return Token(access_token=access)


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: Register, session: Session = Depends(get_session)):
    return service.register(session, data)


@router.post("/login", response_model=Token)
def login(data: Login, response: Response, session: Session = Depends(get_session)):
    return respond(response, service.login(session, data))


@router.post("/refresh", response_model=Token)
def refresh(
    response: Response,
    refresh_token: str | None = Cookie(None),
    session: Session = Depends(get_session),
):
    return respond(response, service.refresh(session, refresh_token))


@router.post("/logout", status_code=204)
def logout(
    response: Response,
    refresh_token: str | None = Cookie(None),
    session: Session = Depends(get_session),
):
    service.logout(session, refresh_token)
    response.delete_cookie(COOKIE, path="/api/auth")
