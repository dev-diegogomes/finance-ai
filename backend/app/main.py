import logging

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.modules.auth.router import router as auth_router
from app.modules.users.router import router as users_router

logger = logging.getLogger(__name__)
app = FastAPI(title="Finance AI")
app.include_router(auth_router)
app.include_router(users_router)


@app.get("/api/health")
def health(session: Session = Depends(get_session)) -> dict[str, str]:
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.exception("Falha ao consultar o banco")
        raise HTTPException(status_code=503, detail="Banco de dados indisponível")
    return {"status": "ok", "database": "ok"}
