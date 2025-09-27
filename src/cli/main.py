"""
Main CLI entry point for Ethereum Transaction Analyzer.
"""

import argparse
import sys
import os
from datetime import datetime
from typing import Optional
from pathlib import Path

from ..services import EtherscanAPI, CSVExporter
from ..services.transaction_processor import TransactionProcessor
from ..utils import setup_logging, validate_address, validate_api_key

# Load environment variables from .env file if it exists
def load_env_file():
    """Load environment variables from .env file."""
    env_file = Path('.env')
    if env_file.exists():
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key] = value


def create_parser() -> argparse.ArgumentParser:
    """Create command line argument parser."""
    parser = argparse.ArgumentParser(
        description="Ethereum wallet transaction analyzer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m src.cli.main 0xa39b189482f984388a34460636fea9eb181ad1a6
  python -m src.cli.main 0xa39b189482f984388a34460636fea9eb181ad1a6 -o transactions.csv
  python -m src.cli.main 0xa39b189482f984388a34460636fea9eb181ad1a6 --api-key YOUR_KEY
        """
    )
    
    parser.add_argument('address', help='Ethereum wallet address to analyze')
    parser.add_argument('-o', '--output', help='Output CSV file path (default: auto-generated)')
    parser.add_argument('--api-key', help='Etherscan API key (or set ETHERSCAN_API_KEY env var)')
    parser.add_argument('--start-block', type=int, default=0, help='Starting block number')
    parser.add_argument('--end-block', type=int, default=99999999, help='Ending block number')
    parser.add_argument('--rate-limit', type=float, default=0.2, help='Rate limit in seconds between requests')
    parser.add_argument('--chainid', type=int, default=1, help='Chain ID (1 for Ethereum mainnet)')
    parser.add_argument('--log-level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'], 
                       help='Log level (overrides LOG_LEVEL env var and --verbose)')
    parser.add_argument('--verbose', action='store_true', help='Verbose output (sets log level to DEBUG)')
    
    return parser


def main() -> int:
    """Main CLI entry point."""
    # Load environment variables from .env file
    load_env_file()
    
    parser = create_parser()
    args = parser.parse_args()
    
    # Setup logging with priority: --log-level > --verbose > LOG_LEVEL env var
    if args.log_level:
        log_level = args.log_level
    elif args.verbose:
        log_level = 'DEBUG'
    else:
        log_level = os.getenv('LOG_LEVEL')
    
    logger = setup_logging(args.verbose, log_level)
    
    try:
        # Validate inputs
        if not validate_address(args.address):
            return 1
        
        # Get API key
        api_key = args.api_key or os.getenv('ETHERSCAN_API_KEY')
        if not api_key:
            print("Error: Etherscan API key required. Set ETHERSCAN_API_KEY environment variable or use --api-key", file=sys.stderr)
            print("Get your free API key at: https://etherscan.io/apis", file=sys.stderr)
            return 1
        
        if not validate_api_key(api_key):
            return 1
        
        # Generate output filename if not provided
        if not args.output:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            args.output = f"transactions_{args.address[:10]}_{timestamp}.csv"
        
        print(f"Analyzing transactions for address: {args.address}")
        print(f"Output file: {args.output}")
        print(f"Block range: {args.start_block} to {args.end_block}")
        
        # Initialize services with V2 API
        api = EtherscanAPI(api_key, rate_limit=args.rate_limit, chainid=args.chainid)
        processor = TransactionProcessor()
        exporter = CSVExporter()
        
        # Fetch transactions
        print("Fetching transactions...")
        logger.info(f"Starting transaction fetch for address {args.address}")
        
        raw_transactions = api.get_transactions(args.address, args.start_block, args.end_block)
        
        if args.verbose:
            print("API calls completed successfully")
        
        if not raw_transactions:
            print("No transactions found")
            logger.info("No transactions found for the specified criteria")
            return 0
        
        print(f"Found {len(raw_transactions)} raw transactions")
        logger.info(f"Retrieved {len(raw_transactions)} raw transactions")
        
        # Process transactions
        print("Processing transactions...")
        processed_transactions = processor.process_transactions(raw_transactions)
        
        print(f"Successfully processed {len(processed_transactions)} transactions")
        
        # Export to CSV
        print("Exporting to CSV...")
        exporter.export_transactions(processed_transactions, args.output)
        
        # Show detailed summary
        summary = processor.get_transaction_summary(processed_transactions)
        print(f"\n📊 Transaction Summary:")
        print(f"  Total transactions: {summary['total']}")
        
        if 'by_type' in summary:
            for tx_type, count in summary['by_type'].items():
                print(f"  {tx_type}: {count}")
        
        print(f"\n💰 Financial Summary:")
        print(f"  Total value transferred: {summary['total_value']:.6f} ETH")
        print(f"  Total gas fees: {summary['total_gas_fee']:.6f} ETH")
        
        logger.info(f"Analysis completed successfully. Exported {len(processed_transactions)} transactions")
        return 0
        
    except KeyboardInterrupt:
        logger.info("Analysis interrupted by user")
        print("\n⚠️  Analysis interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
