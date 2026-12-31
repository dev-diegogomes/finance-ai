"""CRUD de registros que pertencem ao usuário autenticado."""

from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.modules.auth.dependencies import current_user
from app.modules.users.models import User


def commit(session: Session, conflict: str) -> None:
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(409, conflict)


def get_owned(session: Session, model, item_id: int, user_id: int):
    item = session.scalar(
        select(model).where(model.id == item_id, model.user_id == user_id)
    )
    if not item:
        raise HTTPException(404, "Registro não encontrado")
    return item


def crud_router(
    *, name: str, model, create: type[BaseModel], update: type[BaseModel],
    out: type[BaseModel], duplicate: str, in_use: str,
) -> APIRouter:
    router = APIRouter(prefix=f"/api/{name}", tags=[name])
    item_path = Path(ge=1, le=2_147_483_647)

    @router.get("", response_model=list[out])
    def list_items(
        user: User = Depends(current_user), session: Session = Depends(get_session)
    ):
        query = select(model).where(model.user_id == user.id).order_by(model.name)
        return session.scalars(query).all()

    @router.post("", response_model=out, status_code=201)
    def create_item(
        data: create,
        user: User = Depends(current_user),
        session: Session = Depends(get_session),
    ):
        item = model(user_id=user.id, **data.model_dump())
        session.add(item)
        commit(session, duplicate)
        return item

    @router.put("/{item_id}", response_model=out)
    def update_item(
        data: update,
        item_id: int = item_path,
        user: User = Depends(current_user),
        session: Session = Depends(get_session),
    ):
        item = get_owned(session, model, item_id, user.id)
        for field, value in data.model_dump().items():
            setattr(item, field, value)
        commit(session, duplicate)
        return item

    @router.delete("/{item_id}", status_code=204)
    def delete_item(
        item_id: int = item_path,
        user: User = Depends(current_user),
        session: Session = Depends(get_session),
    ):
        session.delete(get_owned(session, model, item_id, user.id))
        commit(session, in_use)

    return router
