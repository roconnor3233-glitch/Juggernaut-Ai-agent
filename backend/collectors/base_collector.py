"""
Base data collector class.
"""

from typing import Dict, Any, Optional
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from utils.logger import get_logger

logger = get_logger(__name__)


class BaseDataCollector(ABC):
    """Base class for all data collectors."""
    
    def __init__(self, name: str, source_type: str):
        """
        Initialize data collector.
        
        Args:
            name: Collector name
            source_type: Type of data source (api, scraper, manual)
        """
        self.name = name
        self.source_type = source_type
        self.last_fetch = None
        self.last_error = None
        
        logger.info(f"Initialized {name} data collector")
    
    @abstractmethod
    async def collect(self, **kwargs) -> Dict[str, Any]:
        """
        Collect data from source.
        Must be implemented by subclasses.
        
        Returns:
            Collected data
        """
        pass
    
    async def fetch(self, **kwargs) -> Optional[Dict[str, Any]]:
        """
        Fetch data with error handling.
        
        Returns:
            Collected data or None if error
        """
        try:
            logger.info(f"Fetching data from {self.name}")
            data = await self.collect(**kwargs)
            self.last_fetch = datetime.now(timezone.utc)
            self.last_error = None
            logger.info(f"Successfully fetched data from {self.name}")
            return data
        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Error fetching from {self.name}: {str(e)}")
            return None
    
    def validate_data(self, data: Dict[str, Any]) -> bool:
        """
        Validate collected data.
        Override in subclasses for specific validation.
        
        Args:
            data: Data to validate
        
        Returns:
            True if valid, False otherwise
        """
        return bool(data)

# Made with Bob
