from pydantic import BaseModel


class CartItem(BaseModel):
    product_id: str
    quantity: int


class CartResponse(BaseModel):
    cart_items: list[CartItem]
