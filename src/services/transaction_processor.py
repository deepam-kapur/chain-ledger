"""
Transaction processing and analysis logic.
"""

import logging
from typing import List, Dict, Any
from models.transaction import process_transaction, TransactionData


class TransactionProcessor:
    """Handles transaction processing and analysis."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def process_transactions(self, raw_transactions: List[Dict[str, Any]]) -> List[TransactionData]:
        """Process raw transactions into structured data."""
        processed_transactions = []
        failed_count = 0
        
        self.logger.info(f"🔄 Processing {len(raw_transactions)} raw transactions...")
        
        for i, tx in enumerate(raw_transactions):
            try:
                processed_tx = process_transaction(tx)
                processed_transactions.append(processed_tx)
                
                # Log progress for large datasets
                if (i + 1) % 1000 == 0:
                    self.logger.info(f"📊 Processed {i + 1}/{len(raw_transactions)} transactions...")
                    
            except Exception as e:
                failed_count += 1
                self.logger.warning(f"Failed to process transaction {tx.get('hash', 'unknown')}: {e}")
                continue
        
        if failed_count > 0:
            self.logger.warning(f"⚠️ Failed to process {failed_count} transactions")
        
        self.logger.info(f"✅ Successfully processed {len(processed_transactions)} transactions")
        return processed_transactions
    
    def get_transaction_summary(self, transactions: List[TransactionData]) -> Dict[str, Any]:
        """Generate summary statistics for transactions."""
        if not transactions:
            return {'total': 0, 'total_value': 0.0, 'total_gas_fee': 0.0}
        
        # Basic counts
        total = len(transactions)
        total_value = sum(tx.value for tx in transactions)
        total_gas_fee = sum(tx.gas_fee for tx in transactions)
        
        # Transaction type breakdown
        by_type = {}
        for tx in transactions:
            tx_type = tx.transaction_type.value
            by_type[tx_type] = by_type.get(tx_type, 0) + 1
        
        # Date range
        timestamps = [tx.timestamp for tx in transactions if tx.timestamp]
        date_range = {
            'earliest': min(timestamps) if timestamps else 'N/A',
            'latest': max(timestamps) if timestamps else 'N/A'
        }
        
        return {
            'total': total,
            'total_value': total_value,
            'total_gas_fee': total_gas_fee,
            'by_type': by_type,
            'date_range': date_range
        }
