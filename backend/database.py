from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, insert, update
from models import Token, Reaction, Base
import asyncio
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = "sqlite+aiosqlite:///./coinreacts.db"

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_db():
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()

class DatabaseManager:
    def __init__(self):
        self.engine = engine
        self.session = async_session

    async def add_tokens(self, tokens_data: list):
        """Add tokens to database, avoiding duplicates"""
        async with self.session() as session:
            try:
                for token_data in tokens_data:
                    # Check if token already exists
                    result = await session.execute(
                        select(Token).where(Token.contract_address == token_data['contract_address'])
                    )
                    existing_token = result.scalar_one_or_none()

                    if existing_token:
                        # Update existing token
                        await session.execute(
                            update(Token).where(Token.contract_address == token_data['contract_address']).values(
                                name=token_data['name'],
                                symbol=token_data['symbol'],
                                logo_url=token_data['logo_url']
                            )
                        )
                    else:
                        # Insert new token
                        await session.execute(
                            insert(Token).values(
                                name=token_data['name'],
                                symbol=token_data['symbol'],
                                logo_url=token_data.get('logo_url', ''),
                                contract_address=token_data['contract_address'],
                                price_usd=token_data.get('price_usd', 0.0),
                                fire_count=token_data.get('fire_count', 0),
                                poop_count=token_data.get('poop_count', 0),
                                up_count=token_data.get('up_count', 0),
                                down_count=token_data.get('down_count', 0),
                                last_updated=datetime.utcnow()
                            )
                        )

                await session.commit()
            except Exception as e:
                print(f"Error adding tokens: {e}")
                await session.rollback()

    async def get_tokens_paginated(self, page: int = 1, limit: int = 50):
        """Get paginated tokens from database"""
        async with self.session() as session:
            offset = (page - 1) * limit
            result = await session.execute(
                select(Token).offset(offset).limit(limit)
            )
            tokens = result.scalars().all()
            return [token.__dict__ for token in tokens]

    async def get_token_count(self):
        """Get total number of tokens"""
        async with self.session() as session:
            result = await session.execute(
                select(Token).with_only_columns([Token.id])
            )
            return len(result.all())

    async def update_reaction(self, token_id: int, reaction_type: str, increment: bool = True):
        """Update reaction count for a token"""
        async with self.session() as session:
            # Get current token
            result = await session.execute(
                select(Token).where(Token.id == token_id)
            )
            token = result.scalar_one_or_none()

            if token:
                if reaction_type == 'fire':
                    token.fire_count += 1 if increment else -1
                elif reaction_type == 'poop':
                    token.poop_count += 1 if increment else -1
                elif reaction_type == 'up':
                    token.up_count += 1 if increment else -1
                elif reaction_type == 'down':
                    token.down_count += 1 if increment else -1

                # Ensure counts don't go negative
                token.fire_count = max(0, token.fire_count)
                token.poop_count = max(0, token.poop_count)
                token.up_count = max(0, token.up_count)
                token.down_count = max(0, token.down_count)

                await session.commit()
                return token.__dict__

        return None

    async def get_trending_tokens(self, limit: int = 10):
        """Get trending tokens by total reactions"""
        async with self.session() as session:
            result = await session.execute(
                select(Token).order_by(
                    (Token.fire_count + Token.poop_count + Token.up_count + Token.down_count).desc()
                ).limit(limit)
            )
            tokens = result.scalars().all()
            return [token.__dict__ for token in tokens]

# Global database manager instance
db_manager = DatabaseManager()