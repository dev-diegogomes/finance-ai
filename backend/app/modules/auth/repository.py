from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.modules.auth.models import RefreshToken
from app.modules.users.models import User


def find_user(session: Session, email: str) -> User | None:
    return session.scalar(select(User).where(User.email == email))


def find_token(session: Session, token_hash: str) -> RefreshToken | None:
    # FOR UPDATE impede duas renovações simultâneas com o mesmo token.
    query = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    return session.scalar(query.with_for_update())


def revoke_all(session: Session, user_id: int) -> None:
    session.execute(
        update(RefreshToken)
        .where(RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None))
        .values(revoked_at=datetime.now(UTC))
    )
