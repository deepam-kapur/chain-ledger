"""
CSV export functionality for transaction data.
"""

import csv
from typing import List
from models.transaction import TransactionData


class CSVExporter:
    """CSV export functionality for transaction data."""
    
    def export_transactions(self, transactions: List[TransactionData], filename: str) -> None:
        """Export transactions to CSV with proper formatting."""
        if not transactions:
            print("No transactions to export")
            return
        
        fieldnames = [
            'Transaction Hash', 'Date & Time', 'From Address', 'To Address',
            'Transaction Type', 'Asset Contract Address', 'Asset Symbol / Name',
            'Token ID', 'Value / Amount', 'Gas Fee (ETH)'
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for tx in transactions:
                writer.writerow({
                    'Transaction Hash': tx.hash,
                    'Date & Time': tx.timestamp,
                    'From Address': tx.from_address,
                    'To Address': tx.to_address,
                    'Transaction Type': tx.transaction_type.value,
                    'Asset Contract Address': tx.asset_contract,
                    'Asset Symbol / Name': tx.asset_symbol,
                    'Token ID': tx.token_id,
                    'Value / Amount': tx.value,
                    'Gas Fee (ETH)': tx.gas_fee
                })
        
        print(f"Exported {len(transactions)} transactions to {filename}")
