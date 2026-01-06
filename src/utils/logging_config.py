import logging
import sys

def setup_logging():
    """
    Configures the root logger for the application.
    """
    logging.basicConfig(
        level=logging.INFO,
        format='%(name)s.%(funcName)s: %(message)s',
        stream=sys.stdout  # Log to standard output
    )
