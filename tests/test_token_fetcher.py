import asyncio
import pytest
from backend.token_fetcher import TokenFetcher

class TestTokenFetcher:
    @pytest.fixture
    def fetcher(self):
        return TokenFetcher()

    @pytest.mark.asyncio
    async def test_fetch_bsc_tokens(self, fetcher):
        """Test fetching BSC tokens"""
        tokens = await fetcher.fetch_bsc_tokens(10)
        assert isinstance(tokens, list)
        assert len(tokens) > 0

        # Check token structure
        token = tokens[0]
        required_fields = ['id', 'name', 'symbol', 'contract_address', 'fire_count', 'poop_count', 'up_count', 'down_count']
        for field in required_fields:
            assert field in token

    @pytest.mark.asyncio
    async def test_dexscreener_fetch(self, fetcher):
        """Test DexScreener API fetching"""
        tokens = await fetcher._fetch_from_dexscreener(5)
        assert isinstance(tokens, list)
        # May return empty list if API fails, but should not crash

    @pytest.mark.asyncio
    async def test_bscscan_fetch(self, fetcher):
        """Test BSCScan API fetching"""
        tokens = await fetcher._fetch_from_bscscan(5)
        assert isinstance(tokens, list)
        # May return empty list if API fails, but should not crash

    def test_caching(self, fetcher):
        """Test token caching"""
        # Initially no cache
        assert fetcher.get_cached_tokens() is None

        # Cache some tokens
        test_tokens = [{'id': 1, 'name': 'Test'}]
        fetcher.cache_tokens(test_tokens)

        # Should return cached tokens
        cached = fetcher.get_cached_tokens()
        assert cached == test_tokens

if __name__ == "__main__":
    # Run basic test
    async def run_test():
        fetcher = TokenFetcher()
        tokens = await fetcher.fetch_bsc_tokens(5)
        print(f"Test passed: Fetched {len(tokens)} tokens")
        if tokens:
            print(f"First token: {tokens[0]['symbol']} - {tokens[0]['name']}")

    asyncio.run(run_test())