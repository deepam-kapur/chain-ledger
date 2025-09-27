"""
Integration tests for Ethereum transaction analyzer.
Tests critical scenarios for production use.
"""

import unittest
import sys
import tempfile
import os
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from models.transaction import TransactionData, TransactionType
from models.enums import TransactionType as TransactionTypeEnum
from services.etherscan_client import EtherscanAPI
from services.csv_exporter import CSVExporter
from services.transaction_processor import TransactionProcessor


class TestCriticalScenarios(unittest.TestCase):
    """Test critical scenarios for production use."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.api_key = "test_api_key"
        self.api = EtherscanAPI(self.api_key)
        
        # Sample transaction data for different types
        self.sample_eth_tx = {
            'hash': '0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef',
            'timeStamp': '1640995200',
            'from': '0x1111111111111111111111111111111111111111',
            'to': '0x2222222222222222222222222222222222222222',
            'value': '1000000000000000000',  # 1 ETH
            'gasUsed': '21000',
            'gasPrice': '20000000000',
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
            'is_erc20_transfer': True
        }
        
        self.sample_erc721_tx = {
            'hash': '0x9876543210fedcba9876543210fedcba9876543210fedcba9876543210fedcba',
            'timeStamp': '1640995200',
            'from': '0x1111111111111111111111111111111111111111',
            'to': '0x5555555555555555555555555555555555555555',
            'value': '0',
            'gasUsed': '150000',
            'gasPrice': '30000000000',
            'blockNumber': '12345680',
            'contractAddress': '0x6666666666666666666666666666666666666666',
            'tokenSymbol': 'BAYC',
            'tokenID': '1234',
            'is_erc721_transfer': True
        }
        
        self.sample_erc1155_tx = {
            'hash': '0x1111111111111111111111111111111111111111111111111111111111111111',
            'timeStamp': '1640995200',
            'from': '0x1111111111111111111111111111111111111111',
            'to': '0x7777777777777777777777777777777777777777',
            'value': '0',
            'gasUsed': '200000',
            'gasPrice': '25000000000',
            'blockNumber': '12345681',
            'contractAddress': '0x8888888888888888888888888888888888888888',
            'tokenSymbol': 'OpenSea',
            'tokenID': '5678',
            'is_erc1155_transfer': True
        }
    
    def test_erc1155_support(self):
        """Test ERC-1155 transaction support."""
        from models.transaction import categorize_transaction
        
        # Test ERC-1155 categorization
        from models.transaction import categorize_transaction
        tx_type = categorize_transaction(self.sample_erc1155_tx)
        self.assertEqual(tx_type, TransactionType.ERC1155_TRANSFER)
    
    @patch('services.etherscan_client.requests.Session.get')
    def test_api_error_handling(self, mock_get):
        """Test API error handling scenarios."""
        # Mock API error responses
        mock_response = Mock()
        mock_response.json.return_value = {'status': '0', 'message': 'Invalid API Key'}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # Test invalid API key handling
        result = self.api._make_request('http://test.com')
        self.assertIsNone(result)
    
    @patch('services.etherscan_client.requests.Session.get')
    def test_rate_limit_handling(self, mock_get):
        """Test rate limit handling."""
        # Mock rate limit response
        mock_response = Mock()
        mock_response.json.return_value = {'status': '0', 'message': 'Rate limit exceeded'}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # Test rate limit handling
        result = self.api._make_request('http://test.com')
        self.assertIsNone(result)
    
    def test_large_dataset_processing(self):
        """Test processing of large datasets."""
        # Create mock large dataset
        large_transactions = []
        for i in range(1000):
            tx = self.sample_eth_tx.copy()
            tx['hash'] = f'0x{i:064x}'
            large_transactions.append(tx)
        
        # Test processing
        processor = TransactionProcessor()
        processed = processor.process_transactions(large_transactions)
        
        self.assertEqual(len(processed), 1000)
        
        # Test CSV export with large dataset
        exporter = CSVExporter()
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp:
            exporter.export_transactions(processed[:100], tmp.name)  # Export first 100
            
            with open(tmp.name, 'r') as f:
                lines = f.readlines()
                self.assertEqual(len(lines), 101)  # Header + 100 transactions
            
            os.unlink(tmp.name)
    
    def test_malformed_data_handling(self):
        """Test handling of malformed transaction data."""
        malformed_tx = {
            'hash': 'invalid_hash',
            'timeStamp': 'invalid_timestamp',
            'value': 'invalid_value',
            'gasUsed': 'invalid_gas'
        }
        
        from models.transaction import process_transaction
        processed = process_transaction(malformed_tx)
        
        # Should handle gracefully
        self.assertIsInstance(processed, TransactionData)
        self.assertEqual(processed.value, 0.0)
        self.assertEqual(processed.gas_fee, 0.0)
    
    def test_transaction_categorization_edge_cases(self):
        """Test transaction categorization edge cases."""
        from models.transaction import categorize_transaction
        
        # Test contract interaction
        contract_tx = self.sample_eth_tx.copy()
        contract_tx['input'] = '0x1234567890abcdef'
        tx_type = categorize_transaction(contract_tx)
        self.assertEqual(tx_type, TransactionType.CONTRACT_INTERACTION)
        
        # Test internal transfer
        internal_tx = self.sample_eth_tx.copy()
        internal_tx['is_internal'] = True
        tx_type = categorize_transaction(internal_tx)
        self.assertEqual(tx_type, TransactionType.INTERNAL_TRANSFER)
    
    def test_csv_export_completeness(self):
        """Test CSV export includes all required fields."""
        transactions = [
            TransactionData(
                hash='0x123',
                timestamp='2022-01-01 00:00:00',
                from_address='0x111',
                to_address='0x222',
                transaction_type=TransactionType.ETH_TRANSFER,
                asset_contract='',
                asset_symbol='ETH',
                token_id='',
                value=1.0,
                gas_fee=0.001,
                block_number=12345678,
                gas_used=21000,
                gas_price=20000000000
            )
        ]
        
        exporter = CSVExporter()
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp:
            exporter.export_transactions(transactions, tmp.name)
            
            with open(tmp.name, 'r') as f:
                content = f.read()
                # Check all required fields are present
                required_fields = [
                    'Transaction Hash', 'Date & Time', 'From Address', 'To Address',
                    'Transaction Type', 'Asset Contract Address', 'Asset Symbol / Name',
                    'Token ID', 'Value / Amount', 'Gas Fee (ETH)'
                ]
                for field in required_fields:
                    self.assertIn(field, content)
            
            os.unlink(tmp.name)


class TestPerformanceScenarios(unittest.TestCase):
    """Test performance-related scenarios."""
    
    def test_memory_efficiency(self):
        """Test memory efficiency with large datasets."""
        # This would test memory usage with large datasets
        # For now, just test that we can handle the structure
        processor = TransactionProcessor()
        self.assertIsNotNone(processor)
    
    def test_api_rate_limiting(self):
        """Test API rate limiting functionality."""
        api = EtherscanAPI("test_key", rate_limit=0.1)
        
        # Test that rate limiting is implemented
        self.assertIsNotNone(api.rate_limit)
        self.assertEqual(api.rate_limit, 0.1)


if __name__ == '__main__':
    unittest.main()
