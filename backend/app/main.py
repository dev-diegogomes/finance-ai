import logging

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.modules.accounts.router import router as accounts_router
from app.modules.auth.router import router as auth_router
from app.modules.cards.router import cards_router
from app.modules.cards.router import router as invoices_router
from app.modules.categories.router import router as categories_router
from app.modules.reports.router import router as reports_router
from app.modules.transactions.router import router as transactions_router
from app.modules.users.router import router as users_router

logger = logging.getLogger(__name__)
app = FastAPI(title="Finance AI")
for router in (
    auth_router, users_router, accounts_router, categories_router,
    transactions_router, cards_router, invoices_router, reports_router,
):
    app.include_router(router)


@app.get("/api/health")
def health(session: Session = Depends(get_session)) -> dict[str, str]:
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.exception("Falha ao consultar o banco")
        raise HTTPException(status_code=503, detail="Banco de dados indisponível")
    return {"status": "ok", "database": "ok"}
