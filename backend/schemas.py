from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TokenBase(BaseModel):
    name: str
    symbol: str
    logo_url: Optional[str] = None
    contract_address: str
    price_usd: Optional[float] = None

class TokenCreate(TokenBase):
    pass

class Token(TokenBase):
    id: int
    fire_count: int = 0
    poop_count: int = 0
    up_count: int = 0
    down_count: int = 0
    last_updated: datetime

    class Config:
        from_attributes = True

class ReactionRequest(BaseModel):
    reaction: str  # "fire", "poop", "up", "down"

class ReactionResponse(BaseModel):
    message: str
    new_count: int