"""
Validation utilities for Ethereum addresses and data.
"""

import sys


def validate_address(address: str) -> bool:
    """Validate Ethereum address format."""
    if not address.startswith('0x') or len(address) != 42:
        print("Error: Invalid Ethereum address format", file=sys.stderr)
        return False
    return True


def validate_api_key(api_key: str) -> bool:
    """Validate API key format."""
    if not api_key or len(api_key) < 5:  # More lenient for testing
        print("Error: Invalid API key format", file=sys.stderr)
        return False
    return True
