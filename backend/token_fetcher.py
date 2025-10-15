import httpx
import asyncio
from bs4 import BeautifulSoup
import json
from typing import List, Dict, Optional
import time

class TokenFetcher:
    def __init__(self):
        self.dexscreener_url = "https://api.dexscreener.com/latest/dex/tokens"
        self.bsc_tokens_url = "https://api.dexscreener.com/latest/dex/search?q=bsc"
        self.cache = {}
        self.cache_expiry = 300  # 5 minutes

    async def fetch_bsc_tokens(self, limit: int = 1000) -> List[Dict]:
        """Fetch tokens from multiple blockchains using DexScreener API"""
        all_tokens = []

        # Try different blockchain searches
        blockchains = [
            ("solana", "solana"),
            ("ethereum", "ethereum"),
            ("bsc", "bsc"),
            ("polygon", "polygon"),
            ("arbitrum", "arbitrum"),
            ("optimism", "optimism"),
            ("avalanche", "avalanche"),
            ("base", "base")
        ]

        for chain_name, chain_param in blockchains:
            try:
                print(f"Fetching tokens from {chain_name}...")
                tokens = await self._fetch_from_dexscreener_chain(chain_param, min(limit // len(blockchains), 50))
                if tokens:
                    all_tokens.extend(tokens)
                    print(f"Got {len(tokens)} tokens from {chain_name}")
            except Exception as e:
                print(f"Failed to fetch from {chain_name}: {e}")

        # Remove duplicates based on contract address
        unique_tokens = []
        seen_addresses = set()
        for token in all_tokens:
            addr = token.get('contract_address', '').lower()
            if addr and addr not in seen_addresses:
                seen_addresses.add(addr)
                unique_tokens.append(token)

        print(f"Total unique tokens: {len(unique_tokens)}")

        # Fallback to web scraping if we don't have enough tokens
        if len(unique_tokens) < limit:
            try:
                print("Not enough tokens from APIs, trying web scraping...")
                scraped_tokens = await self._scrape_bsc_tokens(limit - len(unique_tokens))
                if scraped_tokens:
                    unique_tokens.extend(scraped_tokens)
                    print(f"Added {len(scraped_tokens)} scraped tokens")
            except Exception as e:
                print(f"Web scraping failed: {e}")
                # Generate mock tokens as last resort
                mock_tokens = self._generate_mock_tokens(limit - len(unique_tokens))
                if mock_tokens:
                    unique_tokens.extend(mock_tokens)
                    print(f"Added {len(mock_tokens)} mock tokens")

        return unique_tokens[:limit]

    async def _fetch_from_dexscreener_chain(self, chain: str, limit: int) -> List[Dict]:
        """Fetch tokens from DexScreener API for a specific chain"""
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                # Search for trending pairs on this chain
                response = await client.get(f"https://api.dexscreener.com/latest/dex/search?q={chain}")
                if response.status_code != 200:
                    return []

                data = response.json()
                pairs = data.get('pairs', [])

                tokens = []
                seen_addresses = set()

                for pair in pairs[:limit * 2]:  # Get more pairs to filter
                    chain_id = pair.get('chainId', '').lower()
                    if chain_id == chain.lower() or chain.lower() in chain_id:

                        base_token = pair.get('baseToken', {})
                        token_address = base_token.get('address', '')
                        token_name = base_token.get('name', 'Unknown')
                        token_symbol = base_token.get('symbol', '???')
                        token_price = float(pair.get('priceUsd', 0) or pair.get('price', 0))

                        if token_address and token_address not in seen_addresses:
                            seen_addresses.add(token_address)
                            token = {
                                'id': len(tokens) + 1,
                                'name': token_name,
                                'symbol': token_symbol,
                                'logo_url': f"https://dd.dexscreener.com/ds-data/tokens/{chain}/{token_address}.png",
                                'contract_address': token_address,
                                'price_usd': token_price,
                                'fire_count': 0,
                                'poop_count': 0,
                                'up_count': 0,
                                'down_count': 0,
                                'last_updated': time.time()
                            }
                            tokens.append(token)

                            if len(tokens) >= limit:
                                break

                return tokens
            except Exception as e:
                print(f"DexScreener {chain} failed: {e}")
                return []

    async def _fetch_from_pancakeswap(self, limit: int) -> List[Dict]:
        """Fetch tokens from PancakeSwap API"""
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                # PancakeSwap API endpoint for tokens
                response = await client.get("https://api.pancakeswap.info/api/v2/tokens")
                if response.status_code == 200:
                    data = response.json()
                    tokens_data = data.get('data', {})

                    tokens = []
                    seen_addresses = set()

                    for address, token_info in tokens_data.items():
                        if address and address not in seen_addresses:
                            seen_addresses.add(address)
                            token = {
                                'id': len(tokens) + 1,
                                'name': token_info.get('name', 'Unknown'),
                                'symbol': token_info.get('symbol', '???'),
                                'logo_url': f"https://assets.coingecko.com/coins/images/9626/small/{address}.png",
                                'contract_address': address,
                                'price_usd': float(token_info.get('price', 0)),
                                'fire_count': 0,
                                'poop_count': 0,
                                'up_count': 0,
                                'down_count': 0,
                                'last_updated': time.time()
                            }
                            tokens.append(token)

                            if len(tokens) >= limit:
                                break

                    print(f"PancakeSwap: collected {len(tokens)} tokens")
                    return tokens
            except Exception as e:
                print(f"PancakeSwap API failed: {e}")

            return []

    async def _fetch_from_bscscan(self, limit: int) -> List[Dict]:
        """Fetch tokens from BSCScan API"""
        async with httpx.AsyncClient(timeout=10.0) as client:
            # BSCScan API for token list
            url = "https://api.bscscan.com/api"
            params = {
                'module': 'token',
                'action': 'listtokens',
                'apikey': 'YourApiKeyToken',  # Free tier
                'page': 1,
                'offset': min(limit, 10000)
            }

            response = await client.get(url, params=params)
            if response.status_code != 200:
                return []

            data = response.json()
            tokens = []

            for token_data in data.get('result', [])[:limit]:
                if isinstance(token_data, dict):
                    token = {
                        'id': len(tokens) + 1,
                        'name': token_data.get('name', 'Unknown'),
                        'symbol': token_data.get('symbol', '???'),
                        'logo_url': f"https://assets.coingecko.com/coins/images/825/small/{token_data.get('contractAddress', '')}.png",
                        'contract_address': token_data.get('contractAddress', ''),
                        'price_usd': 0.0,  # BSCScan doesn't provide prices
                        'fire_count': 0,
                        'poop_count': 0,
                        'up_count': 0,
                        'down_count': 0,
                        'last_updated': time.time()
                    }
                    tokens.append(token)

            return tokens

    async def _scrape_bsc_tokens(self, limit: int) -> List[Dict]:
        """Fallback web scraping method"""
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Scrape from BSCScan or similar
            response = await client.get("https://bscscan.com/tokens", timeout=10.0)
            if response.status_code != 200:
                return []

            soup = BeautifulSoup(response.text, 'lxml')
            tokens = []

            # Parse token table (this is a simplified example)
            rows = soup.find_all('tr')[1:limit+1]  # Skip header

            for i, row in enumerate(rows):
                cols = row.find_all('td')
                if len(cols) >= 4:
                    token = {
                        'id': i + 1,
                        'name': cols[1].text.strip(),
                        'symbol': cols[2].text.strip(),
                        'logo_url': 'https://via.placeholder.com/64x64?text=?',
                        'contract_address': cols[0].find('a')['href'].split('/')[-1] if cols[0].find('a') else '',
                        'price_usd': 0.0,
                        'fire_count': 0,
                        'poop_count': 0,
                        'up_count': 0,
                        'down_count': 0,
                        'last_updated': time.time()
                    }
                    tokens.append(token)

            return tokens

    def get_cached_tokens(self) -> Optional[List[Dict]]:
        """Get cached tokens if still valid"""
        if 'tokens' in self.cache:
            cache_time, tokens = self.cache['tokens']
            if time.time() - cache_time < self.cache_expiry:
                return tokens
        return None

    def cache_tokens(self, tokens: List[Dict]):
        """Cache tokens with timestamp"""
        self.cache['tokens'] = (time.time(), tokens)

    def _generate_mock_tokens(self, count: int) -> List[Dict]:
        """Generate mock tokens as fallback"""
        mock_tokens = []
        for i in range(count):
            token = {
                'id': len(mock_tokens) + 1,
                'name': f'Mock Token {i+1}',
                'symbol': f'MTK{i+1}',
                'logo_url': 'https://via.placeholder.com/64x64?text=?',
                'contract_address': f'0x{i:040x}',
                'price_usd': round(0.01 + (i * 0.001), 4),
                'fire_count': 0,
                'poop_count': 0,
                'up_count': 0,
                'down_count': 0,
                'last_updated': time.time()
            }
            mock_tokens.append(token)
        return mock_tokens