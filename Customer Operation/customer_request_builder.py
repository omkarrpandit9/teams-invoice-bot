#!/usr/bin/env python3
"""
Vendor Request Builder - Based on Customer Request Builder
Uses Simplified Field References for NextWorld API
"""

from typing import Dict, List, Optional, Any
import json


class NextWorldVendorRequestBuilder:
    """
    Builds API requests for NextWorld vendor operations using corrected field format
    Based on the customer request builder structure
    """
    
    def __init__(self):
        """Initialize request builder"""
        self.directory_table = "Directory"
        self.api_endpoint = "v2/data/Directory:fetch"
    
    def build_vendor_fetch_request(self, 
                                   base_url: str,
                                   access_token: str,
                                   filters: Dict[str, Any],
                                   limit: int = 50,
                                   offset: int = 0,
                                   fields: Optional[str] = None) -> Dict[str, Any]:
        """
        Build a fetch request for vendors
        
        Args:
            base_url: Base URL for the API
            access_token: Authentication token
            filters: Filter conditions (should use direct field names, not appData.Field)
            limit: Maximum number of records
            offset: Starting offset
            fields: Comma-separated field names (optional)
            
        Returns:
            Dictionary containing URL, headers, and payload
        """
        
        # Default fields for vendor fetch
        if fields is None:
            fields = self._get_default_vendor_fields()
        
        # Build the request payload with NextWorld API structure
        payload = {
            "nwFilter": filters,
            "nwPaging": {
                "limit": limit,
                "offset": offset
            }
        }
        
        # Build headers
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Application": self.directory_table,
            "NwReadReplicaAllowed": "true"
        }
        
        # Build full URL
        url = f"{base_url}/{self.api_endpoint}"
        
        return {
            "url": url,
            "headers": headers,
            "payload": payload,
            "method": "POST"
        }
    
    def _get_default_vendor_fields(self) -> str:
        """
        Get default fields for vendor fetch requests
        Based on common vendor data requirements
        
        Returns:
            Comma-separated field names
        """
        fields = [
            # Core vendor fields
            "nwId",
            "ContactID", 
            "Name",
            "ContactType",
            "Company",
            
            # Vendor-specific fields
            "ContactRoleGrouping",
            "VendorCode",
            "VendorType",
            "PrimaryPhone",
            "PrimaryEmail",
            "PrimaryAddress",
            
            # Additional contact info
            "AlternatePhone",
            "AlternateEmail",
            "Website",
            "TaxID",
            "Notes",
            
            # System fields
            "nwCreatedDate",
            "nwLastModifiedDate",
            "nwCreatedByUser",
            "nwLastModifiedByUser"
        ]
        
        return ",".join(fields)
    
    def build_vendor_search_with_company_strategy(self,
                                                 base_url: str,
                                                 access_token: str,
                                                 vehicle_company_id: str,
                                                 find_empty_company: bool = True,
                                                 limit: int = 10) -> Dict[str, Any]:
        """
        Build a vendor search with company-based strategy
        
        Args:
            base_url: Base URL for the API
            access_token: Authentication token
            vehicle_company_id: Company ID from the vehicle
            find_empty_company: If True, find vendors with empty/null company
                              If False, find vendors with same company as vehicle
            limit: Maximum number of records
            
        Returns:
            Dictionary containing URL, headers, and payload
        """
        conditions = [
            {"ContactType": "Organization"},
            {"ContactRoleGrouping": {"$multi": ["SUPP", "SUPPCONT"]}},  # Multi-value search for vendor roles
            # Add workflow filter to ensure vendors are ACTIVE
            {"$ex_znwWorkflowInstance:WorkflowCurrentState": {"$in": ["ACTIVESTATE"]}},
            # Add $notempty filters to ensure vendors have contact information
            {"PrimaryPhone": {"$notempty": None}},
            {"PrimaryEmail": {"$notempty": None}},
            {"PrimaryAddress": {"$notempty": None}}
        ]
        
        # Add company filter based on strategy
        if find_empty_company:
            # First try: Find vendors with empty/null company
            conditions.append({"Company": {"$empty": None}})
        else:
            # Fallback: Find vendors with same company as vehicle
            conditions.append({"Company": vehicle_company_id})
        
        # Combine conditions
        filters = {"$and": conditions}
        
        return self.build_vendor_fetch_request(
            base_url=base_url,
            access_token=access_token,
            filters=filters,
            limit=limit,
            offset=0
        )
    
    def build_vendor_search_with_contact_info(self,
                                             base_url: str,
                                             access_token: str,
                                             company_id: str = None,
                                             primary_phone: str = None,
                                             primary_email: str = None,
                                             primary_address: str = None,
                                             limit: int = 10) -> Dict[str, Any]:
        """
        Build a vendor search request with primary contact information filters
        
        Args:
            base_url: Base URL for the API
            access_token: Authentication token
            company_id: Company UUID to filter by (optional)
            primary_phone: Phone number to match (optional)
            primary_email: Email to match (optional)
            primary_address: Address to match (optional)
            limit: Maximum number of records
            
        Returns:
            Dictionary containing URL, headers, and payload
        """
        conditions = [
            {"ContactType": "Organization"},
            {"ContactRoleGrouping": {"$multi": ["SUPP", "SUPPCONT"]}},  # Multi-value search for vendor roles
            # Add workflow filter to ensure vendors are ACTIVE
            {"$ex_znwWorkflowInstance:WorkflowCurrentState": {"$in": ["ACTIVESTATE"]}},
            # Add $notempty filters to ensure vendors have contact information
            {"PrimaryPhone": {"$notempty": None}},
            {"PrimaryEmail": {"$notempty": None}},
            {"PrimaryAddress": {"$notempty": None}}
        ]
        
        if company_id:
            conditions.append({"Company": company_id})
        
        if primary_phone:
            conditions.append({"PrimaryPhone": primary_phone})
        
        if primary_email:
            conditions.append({"PrimaryEmail": primary_email})
        
        if primary_address:
            # Use $contains for address matching since addresses can be complex
            conditions.append({"PrimaryAddress": {"$contains": primary_address}})
        
        # Combine conditions
        if len(conditions) > 1:
            filters = {"$and": conditions}
        else:
            filters = conditions[0]
        
        return self.build_vendor_fetch_request(
            base_url=base_url,
            access_token=access_token,
            filters=filters,
            limit=limit,
            offset=0
        )


if __name__ == "__main__":
    # Example usage
    builder = NextWorldVendorRequestBuilder()
    print("NextWorld Vendor Request Builder initialized successfully")