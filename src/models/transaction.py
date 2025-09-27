"""
Transaction data models and processing logic.
"""

from dataclasses import dataclass
from typing import Dict, Any
from datetime import datetime
from .enums import TransactionType


@dataclass
class TransactionData:
    """Structured transaction data."""
    hash: str
    timestamp: str
    from_address: str
    to_address: str
    transaction_type: TransactionType
    asset_contract: str
    asset_symbol: str
    token_id: str
    value: float
    gas_fee: float
    block_number: int
    gas_used: int
    gas_price: int


def categorize_transaction(tx: Dict[str, Any]) -> TransactionType:
    """Categorize transaction type with proper logic."""
    if tx.get('is_internal'):
        return TransactionType.INTERNAL_TRANSFER
    elif tx.get('is_erc1155_transfer'):
        return TransactionType.ERC1155_TRANSFER
    elif tx.get('is_erc721_transfer'):
        return TransactionType.ERC721_TRANSFER
    elif tx.get('is_erc20_transfer'):
        return TransactionType.ERC20_TRANSFER
    elif tx.get('input') == '0x' and not tx.get('contractAddress'):
        return TransactionType.ETH_TRANSFER
    else:
        return TransactionType.CONTRACT_INTERACTION


def format_timestamp(timestamp: str) -> str:
    """Convert timestamp to readable format."""
    try:
        dt = datetime.fromtimestamp(int(timestamp))
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError):
        return timestamp


def wei_to_eth(wei_str: str) -> float:
    """Convert wei to ETH with proper error handling."""
    try:
        return float(wei_str) / 1e18
    except (ValueError, TypeError):
        return 0.0


def process_transaction(tx: Dict[str, Any]) -> TransactionData:
    """Process and format transaction data with proper validation."""
    transaction_type = categorize_transaction(tx)
    
    # Determine asset symbol
    asset_symbol = 'ETH'
    if transaction_type in [TransactionType.ERC20_TRANSFER, TransactionType.ERC721_TRANSFER]:
        asset_symbol = tx.get('tokenSymbol', tx.get('tokenName', 'Unknown'))
    
    # Calculate gas fee with error handling
    try:
        gas_used = int(tx.get('gasUsed', 0))
    except (ValueError, TypeError):
        gas_used = 0
    
    try:
        gas_price = int(tx.get('gasPrice', 0))
    except (ValueError, TypeError):
        gas_price = 0
    
    gas_fee = wei_to_eth(str(gas_used * gas_price))
    
    return TransactionData(
        hash=tx.get('hash', ''),
        timestamp=format_timestamp(tx.get('timeStamp', '0')),
        from_address=tx.get('from', ''),
        to_address=tx.get('to', ''),
        transaction_type=transaction_type,
        asset_contract=tx.get('contractAddress', ''),
        asset_symbol=asset_symbol,
        token_id=tx.get('tokenID', ''),
        value=wei_to_eth(tx.get('value', '0')),
        gas_fee=gas_fee,
        block_number=int(tx.get('blockNumber', 0)),
        gas_used=gas_used,
        gas_price=gas_price
    )
