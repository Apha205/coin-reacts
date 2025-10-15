from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Token(Base):
    __tablename__ = "tokens"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    symbol = Column(String, nullable=False)
    logo_url = Column(String)
    contract_address = Column(String, unique=True, nullable=False)
    price_usd = Column(Float, default=0.0)
    fire_count = Column(Integer, default=0)
    poop_count = Column(Integer, default=0)
    up_count = Column(Integer, default=0)
    down_count = Column(Integer, default=0)
    last_updated = Column(DateTime, default=datetime.utcnow)

class Reaction(Base):
    __tablename__ = "reactions"

    id = Column(Integer, primary_key=True, index=True)
    token_id = Column(Integer, nullable=False)
    reaction_type = Column(String, nullable=False)  # "fire", "poop", "up", "down"
    user_ip = Column(String, nullable=False)  # Track user by IP for simplicity