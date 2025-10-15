from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import redis
import json
from datetime import datetime
from token_fetcher import TokenFetcher
from database import db_manager, init_db
import asyncio

app = FastAPI(title="CoinReacts API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory cache for simplicity (instead of Redis)
cache = {}
token_fetcher = TokenFetcher()

class ReactionRequest(BaseModel):
    reaction: str  # "fire", "poop", "up", "down"
    remove: bool = False
    previousReaction: Optional[str] = None

@app.get("/tokens")
async def get_tokens(page: int = 1, limit: int = 50):
    """Get paginated tokens with reaction counts from database"""
    # Try cache first
    cache_key = f"tokens_page_{page}_limit_{limit}"
    if cache_key in cache:
        return cache[cache_key]

    # Check if we have tokens in database first
    try:
        db_tokens = await db_manager.get_tokens_paginated(page, limit)
        if db_tokens:
            print(f"Found {len(db_tokens)} tokens in database")
            cache[cache_key] = db_tokens
            return db_tokens
    except Exception as e:
        print(f"Database query failed: {e}")

    # Fallback to API fetching if no tokens in database
    if 'fallback_tokens' not in cache:
        print("No tokens in database, fetching from APIs...")
        all_tokens = await token_fetcher.fetch_bsc_tokens(2000)  # Fetch many tokens
        if all_tokens:
            # Save to database
            try:
                await db_manager.add_tokens(all_tokens)
                print(f"Saved {len(all_tokens)} tokens to database")
            except Exception as e:
                print(f"Failed to save tokens to database: {e}")

            cache['fallback_tokens'] = all_tokens[:50]  # Store first 50 for cache
            print(f"Using fallback in-memory cache with {len(all_tokens)} tokens")

    start = (page - 1) * limit
    end = start + limit
    tokens = cache['fallback_tokens'][start:end] if 'fallback_tokens' in cache else []

    # Cache for 5 minutes
    cache[cache_key] = tokens

    return tokens

@app.post("/tokens/react/{token_id}")
async def react_to_token(token_id: int, reaction: ReactionRequest):
    """Record a reaction to a token in cache"""
    if reaction.reaction not in ["fire", "poop", "up", "down"]:
        raise HTTPException(status_code=400, detail="Invalid reaction type")

    # Update reaction in cache
    if 'fallback_tokens' in cache:
        token = next((t for t in cache['fallback_tokens'] if t["id"] == token_id), None)
        if token:
            count_field = f"{reaction.reaction}_count"
            if reaction.remove and reaction.previousReaction:
                # Remove previous reaction
                prev_field = f"{reaction.previousReaction}_count"
                if token[prev_field] > 0:
                    token[prev_field] -= 1
                # Add new reaction
                token[count_field] += 1
            else:
                token[count_field] += 1
            return {"message": "Reaction recorded", "new_count": token[count_field]}

    raise HTTPException(status_code=404, detail="Token not found")

@app.get("/tokens/trending")
async def get_trending_tokens(limit: int = 10):
    """Get trending tokens by total reaction count from database"""
    cache_key = "trending_tokens"
    if cache_key in cache:
        return cache[cache_key]

    # Get trending from database
    trending = await db_manager.get_trending_tokens(limit)

    # Cache for 10 minutes
    cache[cache_key] = trending

    return trending

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    await init_db()
    print("Database initialized")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)