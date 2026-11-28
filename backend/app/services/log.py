"""
Custom logger for the kg_log services package.
"""

from app.utils.log import setup_custom_logger

LOG = setup_custom_logger("services", stdout=True)
