"""
Logging configuration for the application.
"""

import logging


def setup_logging(verbose: bool = False, log_level: str = None) -> logging.Logger:
    """Setup logging configuration."""
    import os
    
    # Determine log level
    if log_level:
        # Use provided log level
        level = getattr(logging, log_level.upper(), logging.INFO)
    elif verbose:
        # Use DEBUG if verbose flag is set
        level = logging.DEBUG
    else:
        # Check environment variable
        env_log_level = os.getenv('LOG_LEVEL', 'INFO')
        level = getattr(logging, env_log_level.upper(), logging.INFO)
    
    # Clear any existing handlers to avoid duplicate logs
    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Configure root logger
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('ethereum_analyzer.log')
        ],
        force=True  # Force reconfiguration
    )
    
    # Set the level explicitly
    root_logger.setLevel(level)
    
    return logging.getLogger(__name__)
