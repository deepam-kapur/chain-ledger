"""
Etherscan API client with rate limiting and pagination.
"""

import time
import logging
import requests
from typing import List, Dict, Optional


class EtherscanAPI:
    """Etherscan API client with rate limiting and pagination using V2 API."""
    
    def __init__(self, api_key: str, rate_limit: float = 0.2, chainid: int = 1):
        self.api_key = api_key
        self.base_url = "https://api.etherscan.io/v2/api"
        self.chainid = chainid  # 1 for Ethereum mainnet
        self.session = requests.Session()
        self.rate_limit = rate_limit  # seconds between requests
        self.timeout = 60
        self.page_size = 10000
        self.last_request_time = 0
        self.logger = logging.getLogger(__name__)
    
    def _rate_limit_request(self):
        """Implement rate limiting."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.rate_limit:
            time.sleep(self.rate_limit - time_since_last)
        self.last_request_time = time.time()
    
    def _make_request(self, url: str, max_retries: int = 3) -> Optional[Dict]:
        """Make API request with retry logic."""
        for attempt in range(max_retries):
            try:
                self._rate_limit_request()
                response = self.session.get(url, timeout=60)
                response.raise_for_status()
                data = response.json()
                
                if data.get('status') == '1':
                    return data
                elif data.get('message') == 'No transactions found':
                    return {'result': []}
                else:
                    error_msg = data.get('message', 'Unknown error')
                    if 'Invalid API Key' in error_msg:
                        self.logger.error("Invalid API key provided. Please check your Etherscan API key.")
                    elif 'Rate limit' in error_msg or 'Too many requests' in error_msg:
                        self.logger.warning("API rate limit exceeded. Retrying with longer delay...")
                    elif 'NOTOK' in error_msg:
                        self.logger.warning("API returned error. This might be due to invalid parameters or API issues.")
                    else:
                        self.logger.warning(f"API error: {error_msg}")
                    
                    if attempt < max_retries - 1:
                        time.sleep(2 ** attempt)  # Exponential backoff
                        continue
                    return None
                    
            except requests.exceptions.Timeout as e:
                self.logger.warning(f"Request timeout (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    # Longer delay for timeout retries
                    delay = (2 ** attempt) * 2  # Double the delay for timeouts
                    self.logger.info(f"Retrying in {delay} seconds...")
                    time.sleep(delay)
                    continue
                else:
                    self.logger.error("Max retries reached for timeout. Request failed.")
                    return None
                    
            except requests.exceptions.RequestException as e:
                self.logger.warning(f"Request failed (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                return None
        
        return None
    
    def get_transactions(self, address: str, start_block: int = 0, end_block: int = 99999999) -> List[Dict]:
        """Get all transactions for an address with pagination."""
        all_transactions = []
        
        # Get normal transactions
        self.logger.info("🔍 Fetching normal ETH transactions...")
        normal_txs = self._get_paginated_transactions(
            'txlist', address, start_block, end_block
        )
        self.logger.info(f"✅ Found {len(normal_txs)} normal ETH transactions")
        all_transactions.extend(normal_txs)
        
        # Get internal transactions
        self.logger.info("🔍 Fetching internal transactions...")
        internal_txs = self._get_paginated_transactions(
            'txlistinternal', address, start_block, end_block
        )
        for tx in internal_txs:
            tx['is_internal'] = True
        self.logger.info(f"✅ Found {len(internal_txs)} internal transactions")
        all_transactions.extend(internal_txs)
        
        # Get ERC-20 token transfers
        self.logger.info("🔍 Fetching ERC-20 token transfers...")
        erc20_txs = self._get_paginated_transactions(
            'tokentx', address, start_block, end_block
        )
        for tx in erc20_txs:
            tx['is_erc20_transfer'] = True
        self.logger.info(f"✅ Found {len(erc20_txs)} ERC-20 token transfers")
        all_transactions.extend(erc20_txs)
        
        # Get ERC-721 transfers
        self.logger.info("🔍 Fetching ERC-721 NFT transfers...")
        erc721_txs = self._get_paginated_transactions(
            'tokennfttx', address, start_block, end_block
        )
        for tx in erc721_txs:
            tx['is_erc721_transfer'] = True
        self.logger.info(f"✅ Found {len(erc721_txs)} ERC-721 NFT transfers")
        all_transactions.extend(erc721_txs)
        
        # Get ERC-1155 transfers (using tokennfttx with different filtering)
        self.logger.info("🔍 Fetching ERC-1155 NFT transfers...")
        erc1155_txs = self._get_paginated_transactions(
            'tokennfttx', address, start_block, end_block
        )
        for tx in erc1155_txs:
            # Filter for ERC-1155 based on tokenID format or contract characteristics
            if tx.get('tokenID') and len(tx.get('tokenID', '')) > 0:
                tx['is_erc1155_transfer'] = True
        erc1155_filtered = [tx for tx in erc1155_txs if tx.get('is_erc1155_transfer')]
        self.logger.info(f"✅ Found {len(erc1155_filtered)} ERC-1155 NFT transfers")
        all_transactions.extend(erc1155_filtered)
        
        self.logger.info(f"📊 Total transactions fetched: {len(all_transactions)}")
        return all_transactions
    
    def _get_paginated_transactions(self, action: str, address: str, start_block: int, end_block: int) -> List[Dict]:
        """Get transactions with pagination support using V2 API."""
        all_transactions = []
        current_start_block = start_block
        offset = self.page_size
        
        while current_start_block <= end_block:
            # V2 API requires chainid parameter
            url = (f"{self.base_url}?chainid={self.chainid}&module=account&action={action}&address={address}"
                   f"&startblock={current_start_block}&endblock={end_block}&page=1"
                   f"&offset={offset}&sort=asc&apikey={self.api_key}")
            
            data = self._make_request(url)
            if not data or not data.get('result'):
                break
                
            transactions = data['result']
            if not transactions:
                break
                
            all_transactions.extend(transactions)
            
            # If we got fewer than offset, we're done
            if len(transactions) < offset:
                break
                
            # Use the last block number as the new start block
            try:
                last_block = max(int(tx.get('blockNumber', current_start_block)) for tx in transactions)
                current_start_block = last_block + 1
                self.logger.info(f"📦 Fetched {len(transactions)} transactions, last block: {last_block}, continuing from block: {current_start_block}")
            except (ValueError, TypeError):
                # If we can't get block numbers, increment by offset
                self.logger.warning("Could not determine last block number, using offset increment")
                current_start_block += offset
                self.logger.info(f"📦 Fetched {len(transactions)} transactions, continuing from block: {current_start_block}")
            
        return all_transactions
    