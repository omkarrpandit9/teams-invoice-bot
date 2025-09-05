#!/usr/bin/env python3
"""
Vehicle Request Builder
Constructs NextWorld API requests for vehicle operations
"""

from typing import Dict, Any, Optional, List
import json


class VehicleRequestBuilder:
    """
    Builder class to construct properly formatted requests for NextWorld vehicle API endpoints
    """
    
    def __init__(self, api_config: Dict[str, Any]):
        """
        Initialize the request builder with API configuration
        
        Args:
            api_config: Configuration dictionary with base_url, organization_id, etc.
        """
        self.api_config = api_config
        self.base_url = api_config['api_base_url']
        self.organization_id = api_config['organization_id']
        
        # Vehicle table identifier - correct table name
        self.vehicle_table = "nsCoxVehicleAddEdit"
        
        print(f"🔧 Initialized VehicleRequestBuilder:")
        print(f"   Base URL: {self.base_url}")
        print(f"   Organization ID: {self.organization_id}")
        print(f"   Vehicle Table: {self.vehicle_table}")
    
    def build_vehicle_search_request(self, 
                                   filter_conditions: Dict[str, Any],
                                   fields_to_select: List[str] = None,
                                   page_size: int = 500,
                                   page_index: int = 0) -> Dict[str, Any]:
        """
        Build a request for searching vehicles in the nsCoxVehicleAddEdit table
        Uses the same endpoint format as working customer operations: v2/data/{table}:fetch
        
        Args:
            filter_conditions: Dictionary of filter conditions
            fields_to_select: List of specific fields to return (optional)
            page_size: Number of records per page
            page_index: Page index for pagination
            
        Returns:
            Complete request structure for NextWorld API
        """
        print(f"🏗️ Building vehicle search request:")
        print(f"   Filter conditions: {filter_conditions}")
        print(f"   Fields to select: {fields_to_select}")
        print(f"   Page size: {page_size}")
        print(f"   Page index: {page_index}")
        
        # Build request body using the same format as customer operations
        request_body = {
            "nwFilter": filter_conditions,
            "nwPaging": {
                "limit": page_size,
                "offset": page_index
            }
        }
        
        # Note: nwSelect removed - customer operations don't use field selection
        if fields_to_select:
            print(f"⚠️ Field selection ignored - customer operations don't use nwSelect: {fields_to_select[:5]}{'...' if len(fields_to_select) > 5 else ''}")
        
        # Use the same endpoint format as customer operations
        url = f"{self.base_url}/v2/data/{self.vehicle_table}:fetch"
        
        # Construct full request
        full_request = {
            'url': url,
            'method': 'POST',
            'headers': {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            'body': request_body
        }
        
        print(f"🎯 Full request URL: {full_request['url']}")
        print(f"📋 Request body structure built successfully")
        
        return full_request
    
    def build_vehicle_by_id_request(self, vehicle_id: str) -> Dict[str, Any]:
        """
        Build a request to retrieve a specific vehicle by ID
        
        Args:
            vehicle_id: Vehicle record ID
            
        Returns:
            Complete request structure
        """
        print(f"🎯 Building vehicle by ID request for: {vehicle_id}")
        
        full_request = {
            'url': f"{self.base_url}/record/{self.organization_id}/{self.vehicle_table}/{vehicle_id}",
            'method': 'GET',
            'headers': {
                'Accept': 'application/json'
            }
        }
        
        print(f"🔗 Request URL: {full_request['url']}")
        return full_request
    
    def build_vehicle_count_request(self, filter_conditions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build a request to count vehicles matching the filter
        
        Args:
            filter_conditions: Dictionary of filter conditions
            
        Returns:
            Complete request structure for count operation
        """
        print(f"📊 Building vehicle count request:")
        print(f"   Filter conditions: {filter_conditions}")
        
        request_body = {
            "nwQuery": filter_conditions
        }
        
        full_request = {
            'url': f"{self.base_url}/record/{self.organization_id}/{self.vehicle_table}/count",
            'method': 'POST',
            'headers': {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            'body': request_body
        }
        
        print(f"🔗 Count request URL: {full_request['url']}")
        return full_request
    
    def get_default_vehicle_fields(self) -> List[str]:
        """
        Get a list of default vehicle fields to select
        
        Returns:
            List of commonly used vehicle field names
        """
        return [
            "nsCoxVehicleIdentificationNumber",
            "nsCoxStockNumber",
            "nsCoxVehicleMake",
            "nsCoxVehicleModel",
            "nsCoxVehicleYear",
            "nsCoxInventoryType",
            "nsCoxVehicleTrim",
            "nsCoxVehicleColor",
            "nsCoxVehicleMileage",
            "nsCoxVehiclePrice",
            "nsCoxVehicleStatus",
            "nsCoxDateReceived",
            "znwWorkflowInstance",
            "Company",
            "CreatedBy",
            "CreatedOn",
            "ModifiedBy",
            "ModifiedOn",
            "_id"
        ]
    
    def get_essential_vehicle_fields(self) -> List[str]:
        """
        Get a minimal list of essential vehicle fields
        
        Returns:
            List of essential vehicle field names
        """
        return [
            "nsCoxVehicleIdentificationNumber",
            "nsCoxStockNumber",
            "nsCoxVehicleMake",
            "nsCoxVehicleModel",
            "nsCoxVehicleYear",
            "nsCoxInventoryType",
            "znwWorkflowInstance",
            "_id"
        ]
    
    def log_request_details(self, request: Dict[str, Any], request_type: str = "Vehicle Search"):
        """
        Log detailed request information for debugging
        
        Args:
            request: Request dictionary
            request_type: Type of request for logging
        """
        print(f"\n{'='*60}")
        print(f"📤 {request_type} Request Details:")
        print(f"{'='*60}")
        print(f"🔗 URL: {request['url']}")
        print(f"🎯 Method: {request['method']}")
        print(f"📋 Headers: {request['headers']}")
        
        if 'body' in request:
            print(f"📦 Body:")
            body_str = json.dumps(request['body'], indent=2)
            print(body_str)
        
        print(f"{'='*60}\n")
    
    def validate_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate a request structure
        
        Args:
            request: Request dictionary to validate
            
        Returns:
            Validation results
        """
        validation = {
            'is_valid': True,
            'errors': [],
            'warnings': []
        }
        
        # Check required fields
        if 'url' not in request:
            validation['errors'].append('Missing URL')
            validation['is_valid'] = False
        
        if 'method' not in request:
            validation['errors'].append('Missing method')
            validation['is_valid'] = False
        
        if 'headers' not in request:
            validation['errors'].append('Missing headers')
            validation['is_valid'] = False
        
        # Check URL structure
        if 'url' in request:
            url = request['url']
            if self.organization_id not in url:
                validation['warnings'].append('Organization ID not found in URL')
            if self.vehicle_table not in url:
                validation['warnings'].append('Vehicle table not found in URL')
        
        # Check content type for POST requests
        if request.get('method') == 'POST':
            headers = request.get('headers', {})
            if headers.get('Content-Type') != 'application/json':
                validation['warnings'].append('Content-Type should be application/json for POST requests')
        
        return validation
