from sqlalchemy import CheckConstraint, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base import Base, Owned


class Category(Owned, Base):
    __tablename__ = "categories"
    __table_args__ = (
        UniqueConstraint("id", "user_id", "kind"),
        UniqueConstraint("user_id", "kind", "name"),
        CheckConstraint("kind IN ('income', 'expense')", name="kind"),
    )

    name: Mapped[str] = mapped_column(String(60))
    kind: Mapped[str] = mapped_column(String(7))
