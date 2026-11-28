"""
Custom logger for the kg_log router package.
"""

from app.utils.log import setup_custom_logger

LOG = setup_custom_logger("routers", stdout=True)
