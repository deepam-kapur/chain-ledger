"""
Enumerations for transaction types and other constants.
"""

from enum import Enum


class TransactionType(Enum):
    """Transaction type enumeration."""
    ETH_TRANSFER = "ETH Transfer"
    ERC20_TRANSFER = "ERC-20 Transfer"
    ERC721_TRANSFER = "ERC-721 Transfer"
    ERC1155_TRANSFER = "ERC-1155 Transfer"
    INTERNAL_TRANSFER = "Internal Transfer"
    CONTRACT_INTERACTION = "Contract Interaction"


class APIProvider(Enum):
    """API provider enumeration."""
    ETHERSCAN = "etherscan"
    ALCHEMY = "alchemy"
    INFURA = "infura"


class ErrorType(Enum):
    """Error type enumeration."""
    NETWORK_ERROR = "network_error"
    API_ERROR = "api_error"
    VALIDATION_ERROR = "validation_error"
    PROCESSING_ERROR = "processing_error"
