from pydantic import BaseModel


class ProductSummary(BaseModel):
    id: str
    name: str
    price: int | float


class ProductsPageResponse(BaseModel):
    current_page: int
    data: list[ProductSummary]
