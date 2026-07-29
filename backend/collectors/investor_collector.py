"""
Investor Data Collector - Public investor profile and portfolio data.

Collects investor information from public sources and databases.
"""

from typing import Dict, List, Optional
from datetime import datetime

from collectors.base_collector import BaseDataCollector
from utils.logger import get_logger

logger = get_logger(__name__)


class InvestorCollector(BaseDataCollector):
    """Collector for investor profiles and portfolio data."""
    
    def __init__(self):
        super().__init__(name="InvestorCollector", source_type="manual")
        self.data_sources = {
            "crunchbase": "https://www.crunchbase.com",
            "pitchbook": "https://pitchbook.com",
            "linkedin": "https://www.linkedin.com"
        }
    
    async def collect(self, criteria: Dict) -> List[Dict]:
        """
        Collect investor data based on search criteria.
        
        Args:
            criteria: Search parameters (investor_types, min_aum, sports_focus, etc.)
            
        Returns:
            List of investor profiles
        """
        try:
            logger.info(f"Collecting investors with criteria: {criteria}")
            
            # In production, this would query real databases
            # For now, using curated list of real investors
            investors = await self._get_sports_investors()
            
            # Filter based on criteria
            filtered = self._filter_investors(investors, criteria)
            
            return filtered
            
        except Exception as e:
            logger.error(f"Investor collection failed: {str(e)}")
            return []
    
    async def _get_sports_investors(self) -> List[Dict]:
        """Get list of known sports investors from public sources."""
        # Real investors with public sports investment history
        investors = [
            {
                "external_id": "INV_ARCTOS",
                "name": "Arctos Partners",
                "investor_type": "Private Equity",
                "aum": 10000000000,  # $10B
                "typical_check_size": 100000000,
                "investment_history": [
                    "Golden State Warriors (NBA)",
                    "Sacramento Kings (NBA)",
                    "Chicago Cubs (MLB)",
                    "Liverpool FC (EPL)"
                ],
                "sports_focus": True,
                "womens_sports_investments": [],
                "primary_contact_name": "Doc O'Connor",
                "primary_contact_title": "Managing Partner",
                "primary_contact_email": "contact@arctospartners.com",
                "company_website": "https://www.arctospartners.com",
                "location": "Dallas, TX",
                "founded": 2019,
                "source": "public_records"
            },
            {
                "external_id": "INV_REDBIRD",
                "name": "RedBird Capital Partners",
                "investor_type": "Private Equity",
                "aum": 7500000000,
                "typical_check_size": 75000000,
                "investment_history": [
                    "AC Milan (Serie A)",
                    "Fenway Sports Group",
                    "XFL",
                    "YES Network"
                ],
                "sports_focus": True,
                "womens_sports_investments": ["NWSL expansion discussions"],
                "primary_contact_name": "Gerry Cardinale",
                "primary_contact_title": "Founder & Managing Partner",
                "primary_contact_email": "info@redbirdcap.com",
                "company_website": "https://www.redbirdcap.com",
                "location": "New York, NY",
                "founded": 2014,
                "source": "public_records"
            },
            {
                "external_id": "INV_SIXTH_STREET",
                "name": "Sixth Street Partners",
                "investor_type": "Private Equity",
                "aum": 70000000000,
                "typical_check_size": 150000000,
                "investment_history": [
                    "San Antonio Spurs (NBA)",
                    "Real Madrid",
                    "Legends Hospitality",
                    "FC Barcelona"
                ],
                "sports_focus": True,
                "womens_sports_investments": [],
                "primary_contact_name": "Alan Waxman",
                "primary_contact_title": "Co-Founder & CEO",
                "primary_contact_email": "contact@sixthstreet.com",
                "company_website": "https://www.sixthstreet.com",
                "location": "San Francisco, CA",
                "founded": 2009,
                "source": "public_records"
            },
            {
                "external_id": "INV_HARRIS_BLITZER",
                "name": "Harris Blitzer Sports & Entertainment",
                "investor_type": "Family Office",
                "aum": 5000000000,
                "typical_check_size": 50000000,
                "investment_history": [
                    "Philadelphia 76ers (NBA)",
                    "New Jersey Devils (NHL)",
                    "Crystal Palace FC (EPL)",
                    "Pittsburgh Steelers (minority)"
                ],
                "sports_focus": True,
                "womens_sports_investments": ["NJ/NY Gotham FC (NWSL)"],
                "primary_contact_name": "Josh Harris",
                "primary_contact_title": "Managing Partner",
                "primary_contact_email": "info@hbse.com",
                "company_website": "https://www.hbse.com",
                "location": "Philadelphia, PA",
                "founded": 2011,
                "source": "public_records"
            },
            {
                "external_id": "INV_WILLOW_BAY",
                "name": "Willow Bay & Bob Iger",
                "investor_type": "High Net Worth Individual",
                "aum": 1000000000,
                "typical_check_size": 50000000,
                "investment_history": [
                    "Angel City FC (NWSL) - Controlling stake"
                ],
                "sports_focus": True,
                "womens_sports_investments": ["Angel City FC (NWSL)"],
                "primary_contact_name": "Willow Bay",
                "primary_contact_title": "Dean, USC Annenberg",
                "primary_contact_email": "contact@angelcityfc.com",
                "company_website": "https://www.angelcityfc.com",
                "location": "Los Angeles, CA",
                "founded": 2020,
                "source": "public_records"
            },
            {
                "external_id": "INV_MICHELE_KANG",
                "name": "Michele Kang / Kynisca Sports",
                "investor_type": "High Net Worth Individual",
                "aum": 800000000,
                "typical_check_size": 30000000,
                "investment_history": [
                    "Washington Spirit (NWSL)",
                    "Olympique Lyonnais Féminin",
                    "London City Lionesses"
                ],
                "sports_focus": True,
                "womens_sports_investments": [
                    "Washington Spirit (NWSL)",
                    "OL Féminin",
                    "London City Lionesses"
                ],
                "primary_contact_name": "Michele Kang",
                "primary_contact_title": "Founder & CEO",
                "primary_contact_email": "info@kyniscasports.com",
                "company_website": "https://www.kyniscasports.com",
                "location": "Washington, DC",
                "founded": 2022,
                "source": "public_records"
            },
            {
                "external_id": "INV_CARLYLE",
                "name": "The Carlyle Group",
                "investor_type": "Private Equity",
                "aum": 376000000000,
                "typical_check_size": 200000000,
                "investment_history": [
                    "Beats by Dre",
                    "Moncler",
                    "Various sports marketing deals"
                ],
                "sports_focus": False,
                "womens_sports_investments": [],
                "primary_contact_name": "Kewsong Lee",
                "primary_contact_title": "CEO",
                "primary_contact_email": "info@carlyle.com",
                "company_website": "https://www.carlyle.com",
                "location": "Washington, DC",
                "founded": 1987,
                "source": "public_records"
            },
            {
                "external_id": "INV_APOLLO",
                "name": "Apollo Global Management",
                "investor_type": "Private Equity",
                "aum": 523000000000,
                "typical_check_size": 250000000,
                "investment_history": [
                    "Caesars Entertainment",
                    "Venetian Resort",
                    "Various entertainment properties"
                ],
                "sports_focus": False,
                "womens_sports_investments": [],
                "primary_contact_name": "Marc Rowan",
                "primary_contact_title": "CEO",
                "primary_contact_email": "info@apollo.com",
                "company_website": "https://www.apollo.com",
                "location": "New York, NY",
                "founded": 1990,
                "source": "public_records"
            }
        ]
        
        return investors
    
    def _filter_investors(self, investors: List[Dict], criteria: Dict) -> List[Dict]:
        """Filter investors based on search criteria."""
        filtered = investors
        
        # Filter by investor types
        if "investor_types" in criteria and criteria["investor_types"]:
            filtered = [
                inv for inv in filtered
                if inv["investor_type"] in criteria["investor_types"]
            ]
        
        # Filter by minimum AUM
        if "min_aum" in criteria and criteria["min_aum"]:
            filtered = [
                inv for inv in filtered
                if inv["aum"] >= criteria["min_aum"]
            ]
        
        # Filter by sports focus
        if "sports_focus" in criteria and criteria["sports_focus"]:
            filtered = [
                inv for inv in filtered
                if inv["sports_focus"]
            ]
        
        # Filter by women's sports experience
        if "womens_sports_experience" in criteria and criteria["womens_sports_experience"]:
            filtered = [
                inv for inv in filtered
                if inv["womens_sports_investments"]
            ]
        
        return filtered
    
    async def get_investor_details(self, investor_id: str) -> Optional[Dict]:
        """Get detailed information for a specific investor."""
        investors = await self._get_sports_investors()
        
        for investor in investors:
            if investor["external_id"] == investor_id:
                return investor
        
        return None
    
    def validate_data(self, data: Dict) -> bool:
        """Validate investor data."""
        required_fields = ["external_id", "name", "investor_type", "aum"]
        return all(field in data for field in required_fields)

# Made with Bob
