from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.core.crud import crud_router
from app.modules.categories.models import Category


class CategoryUpdate(BaseModel):
    """O tipo (receita ou despesa) não muda depois de criado."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=60)


class CategoryIn(CategoryUpdate):
    kind: Literal["income", "expense"]


class CategoryOut(CategoryIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


router = crud_router(
    name="categories", model=Category, create=CategoryIn, update=CategoryUpdate,
    out=CategoryOut, duplicate="Já existe uma categoria com esse nome",
    in_use="Categoria em uso e não pode ser excluída",
)
