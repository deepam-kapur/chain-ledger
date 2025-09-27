"""
Tests for data models and transaction processing.
"""

import unittest
import sys
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from models.transaction import (
    categorize_transaction, format_timestamp, wei_to_eth, 
    process_transaction, TransactionData
)
from models.enums import TransactionType


class TestTransactionModels(unittest.TestCase):
    """Test transaction models and processing."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sample_eth_tx = {
            'hash': '0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef',
            'timeStamp': '1640995200',
            'from': '0x1111111111111111111111111111111111111111',
            'to': '0x2222222222222222222222222222222222222222',
            'value': '1000000000000000000',  # 1 ETH in wei
            'gasUsed': '21000',
            'gasPrice': '20000000000',  # 20 gwei
            'blockNumber': '12345678',
            'input': '0x'
        }
        
        self.sample_erc20_tx = {
            'hash': '0xabcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890',
            'timeStamp': '1640995200',
            'from': '0x1111111111111111111111111111111111111111',
            'to': '0x3333333333333333333333333333333333333333',
            'value': '1000000000000000000',
            'gasUsed': '65000',
            'gasPrice': '20000000000',
            'blockNumber': '12345679',
            'contractAddress': '0x4444444444444444444444444444444444444444',
            'tokenSymbol': 'USDC',
            'tokenName': 'USD Coin',
            'is_erc20_transfer': True
        }
    
    def test_wei_to_eth_conversion(self):
        """Test wei to ETH conversion."""
        self.assertEqual(wei_to_eth('1000000000000000000'), 1.0)
        self.assertEqual(wei_to_eth('500000000000000000'), 0.5)
        self.assertEqual(wei_to_eth('0'), 0.0)
        self.assertEqual(wei_to_eth('invalid'), 0.0)
    
    def test_timestamp_formatting(self):
        """Test timestamp formatting."""
        result = format_timestamp('1640995200')
        self.assertTrue('2022-01-01' in result)
        self.assertEqual(format_timestamp('invalid'), 'invalid')
        self.assertEqual(format_timestamp(''), '')
    
    def test_transaction_categorization(self):
        """Test transaction categorization logic."""
        # ETH transfer
        eth_tx = self.sample_eth_tx.copy()
        self.assertEqual(categorize_transaction(eth_tx), TransactionType.ETH_TRANSFER)
        
        # ERC-20 transfer
        erc20_tx = self.sample_erc20_tx.copy()
        self.assertEqual(categorize_transaction(erc20_tx), TransactionType.ERC20_TRANSFER)
        
        # Internal transfer
        internal_tx = self.sample_eth_tx.copy()
        internal_tx['is_internal'] = True
        self.assertEqual(categorize_transaction(internal_tx), TransactionType.INTERNAL_TRANSFER)
        
        # Contract interaction
        contract_tx = self.sample_eth_tx.copy()
        contract_tx['input'] = '0x1234567890abcdef'
        self.assertEqual(categorize_transaction(contract_tx), TransactionType.CONTRACT_INTERACTION)
    
    def test_transaction_processing(self):
        """Test transaction processing."""
        processed = process_transaction(self.sample_eth_tx)
        
        self.assertIsInstance(processed, TransactionData)
        self.assertEqual(processed.hash, self.sample_eth_tx['hash'])
        self.assertEqual(processed.transaction_type, TransactionType.ETH_TRANSFER)
        self.assertEqual(processed.value, 1.0)  # 1 ETH
        self.assertEqual(processed.asset_symbol, 'ETH')
        self.assertEqual(processed.gas_fee, 0.00042)  # 21000 * 20 gwei


if __name__ == '__main__':
    unittest.main()
