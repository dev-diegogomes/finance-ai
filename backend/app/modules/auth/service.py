from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import security
from app.core.config import get_settings
from app.modules.auth import repository
from app.modules.auth.models import RefreshToken
from app.modules.auth.schemas import Login, Register
from app.modules.users.models import User


def register(session: Session, data: Register) -> User:
    user = User(
        name=data.name,
        email=data.email.lower(),
        password_hash=security.password_hash.hash(data.password),
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(409, "E-mail já cadastrado")
    return user


def issue_tokens(session: Session, user_id: int) -> tuple[str, str]:
    refresh = security.new_refresh_token()
    days = get_settings().refresh_token_days
    session.add(
        RefreshToken(
            user_id=user_id,
            token_hash=security.hash_token(refresh),
            expires_at=datetime.now(UTC) + timedelta(days=days),
        )
    )
    session.commit()
    return security.create_access_token(user_id), refresh


def login(session: Session, data: Login) -> tuple[str, str]:
    user = repository.find_user(session, data.email.lower())
    stored = user.password_hash if user else security.DUMMY_HASH
    valid = security.password_hash.verify(data.password, stored)
    if not user or not valid:
        raise HTTPException(401, "E-mail ou senha inválidos")
    return issue_tokens(session, user.id)


def refresh(session: Session, token: str | None) -> tuple[str, str]:
    record = token and repository.find_token(session, security.hash_token(token))
    if not record:
        raise HTTPException(401, "Sessão inválida")
    if record.revoked_at:
        # Token reutilizado: possível roubo, encerra todas as sessões.
        repository.revoke_all(session, record.user_id)
        session.commit()
        raise HTTPException(401, "Sessão inválida")
    if record.expires_at <= datetime.now(UTC):
        raise HTTPException(401, "Sessão expirada")
    record.revoked_at = datetime.now(UTC)
    return issue_tokens(session, record.user_id)


def logout(session: Session, token: str | None) -> None:
    record = token and repository.find_token(session, security.hash_token(token))
    if record and not record.revoked_at:
        record.revoked_at = datetime.now(UTC)
        session.commit()
