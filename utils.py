# utils.py - Utility functions for logging and folder management.
import os
import logging

def setup_logger():
    """Setup logger for consistent console output"""
    logger = logging.getLogger("video_data_collection")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        ch.setFormatter(formatter)
        logger.addHandler(ch)
    return logger

def ensure_folder(path):
    """Ensure a folder exists, create it if it does not"""
    if not os.path.exists(path):
        os.makedirs(path)
