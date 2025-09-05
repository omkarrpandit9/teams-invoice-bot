#!/usr/bin/env python3
"""
Vehicle Business Logic
Uses correct field names without appData prefix for filters
"""

from typing import Dict, List, Optional, Any
from datetime import datetime


class VehicleBusinessLogic:
    """
    Business logic and validation rules for vehicle operations
    Based on NextWorld API field format
    """
    
    def __init__(self):
        """Initialize business logic"""
        pass
    
    def build_active_vehicle_filters(self, company_id=None, vin=None, stock_number=None, 
                                   make=None, model=None, year=None, inventory_type=None,
                                   include_company_filter=True):
        """
        Build filters for active vehicle search with optional company and vehicle info
        Uses direct field names (without appData prefix) as required by NextWorld API
        
        Args:
            company_id: Company UUID to filter by (optional)
            vin: Vehicle VIN to match (optional)
            stock_number: Stock number to match (optional)
            make: Vehicle make to match (optional)
            model: Vehicle model to match (optional)
            year: Vehicle year to match (optional)
            inventory_type: Inventory type (NEW, USED, etc.) (optional)
            include_company_filter: Whether to include company filter (default True)
            
        Returns:
            Dictionary of filter conditions properly structured for NextWorld API
        """
        print(f"🔧 Building vehicle filters:")
        print(f"   Company ID: {company_id}")
        print(f"   VIN: {vin}")
        print(f"   Stock Number: {stock_number}")
        print(f"   Make: {make}")
        print(f"   Model: {model}")
        print(f"   Year: {year}")
        print(f"   Inventory Type: {inventory_type}")
        print(f"   Include Company Filter: {include_company_filter}")
        
        # Build the filter conditions (using direct field names, not appData.Field)
        filter_conditions = []
        
        # Always filter for active vehicles - matching customer filter structure
        filter_conditions.append({"$ex_znwWorkflowInstance:WorkflowCurrentState": {"$in": ["ACTIVESTATE"]}})
        
        # Company filter - only if requested and provided
        if include_company_filter and company_id:
            filter_conditions.append({"Company": company_id})
            print(f"✅ Added company filter: {company_id}")
        elif not include_company_filter:
            print(f"🌐 Company filter disabled - searching all companies")
        
        # VIN filter - if available - using customer filter structure
        if vin:
            filter_conditions.append({"$ex_nsCoxVehicleIdentificationNumber:nsCoxVehicleIdentificationNumber": vin})
            print(f"✅ Added VIN filter: {vin}")
        
        # Stock number filter - if available - using customer filter structure
        if stock_number:
            filter_conditions.append({"$ex_nsCoxStockNumber:nsCoxStockNumber": stock_number})
            print(f"✅ Added stock number filter: {stock_number}")
        
        # Make filter - if available
        if make:
            filter_conditions.append({"nsCoxVehicleMake": {"$contains": make}})
            print(f"✅ Added make filter: {make}")
        
        # Model filter - if available  
        if model:
            filter_conditions.append({"nsCoxVehicleModel": {"$contains": model}})
            print(f"✅ Added model filter: {model}")
        
        # Year filter - if available
        if year:
            filter_conditions.append({"nsCoxVehicleYear": year})
            print(f"✅ Added year filter: {year}")
        
        # Inventory type filter - if available
        if inventory_type:
            if isinstance(inventory_type, list):
                filter_conditions.append({"nsCoxInventoryType": {"$multi": inventory_type}})
            else:
                filter_conditions.append({"nsCoxInventoryType": inventory_type})
            print(f"✅ Added inventory type filter: {inventory_type}")
        
        # Combine all conditions using $and
        if len(filter_conditions) > 1:
            final_filter = {"$and": filter_conditions}
        elif len(filter_conditions) == 1:
            final_filter = filter_conditions[0]
        else:
            # Fallback to basic active vehicle filter
            final_filter = {
                "$ex_znwWorkflowInstance:WorkflowCurrentState": {"$in": ["ACTIVESTATE"]}
            }
        
        print(f"🎯 Final filter structure: {final_filter}")
        return final_filter
    
    def build_vehicle_search_by_vin(self, vin: str, company_id: Optional[str] = None):
        """
        Build filters specifically for vehicle VIN search
        
        Args:
            vin: VIN to search for
            company_id: Optional company filter
            
        Returns:
            Dictionary of filter conditions
        """
        print(f"🔍 Building vehicle VIN search:")
        print(f"   VIN: {vin}")
        print(f"   Company ID: {company_id}")
        
        conditions = [
            {"$ex_nsCoxVehicleIdentificationNumber:nsCoxVehicleIdentificationNumber": vin},
            {"$ex_znwWorkflowInstance:WorkflowCurrentState": {"$in": ["ACTIVESTATE"]}}
        ]
        
        if company_id:
            conditions.append({"Company": company_id})
        
        return {"$and": conditions}
    
    def build_vehicle_search_by_stock_number(self, stock_number: str, company_id: Optional[str] = None):
        """
        Build filters specifically for vehicle stock number search
        
        Args:
            stock_number: Stock number to search for
            company_id: Optional company filter
            
        Returns:
            Dictionary of filter conditions
        """
        print(f"🔍 Building vehicle stock number search:")
        print(f"   Stock Number: {stock_number}")
        print(f"   Company ID: {company_id}")
        
        conditions = [
            {"$ex_nsCoxStockNumber:nsCoxStockNumber": stock_number},
            {"$ex_znwWorkflowInstance:WorkflowCurrentState": {"$in": ["ACTIVESTATE"]}}
        ]
        
        if company_id:
            conditions.append({"Company": company_id})
        
        return {"$and": conditions}
    
    def build_all_active_vehicles_search(self, inventory_types: List[str] = None):
        """
        Build filters for all active vehicles search
        
        Args:
            inventory_types: List of inventory types to include (NEW, USED, etc.) - DEPRECATED, no longer used
            
        Returns:
            Dictionary of filter conditions
        """
        print(f"🌐 Building all active vehicles search:")
        print(f"   Using ACTIVE workflow state, VIN and stock number required")
        
        conditions = [
            {"$ex_znwWorkflowInstance:WorkflowCurrentState": {"$in": ["ACTIVE"]}},
            {"nsCoxVehicleIdentificationNumber": {"$notempty": True}},
            {"nsCoxStockNumber": {"$notempty": True}}
        ]
        
        # Note: inventory_types parameter is ignored as per requirements
        if inventory_types:
            print(f"   ⚠️ Inventory types filter removed as per requirements: {inventory_types}")
        
        return {"$and": conditions}
    
    def validate_vehicle_data(self, vehicle_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and clean vehicle data
        
        Args:
            vehicle_data: Raw vehicle data from API
            
        Returns:
            Dictionary with validation results
        """
        validation_results = {
            'is_valid': True,
            'warnings': [],
            'errors': [],
            'cleaned_data': {}
        }
        
        app_data = vehicle_data.get('appData', {})
        
        # Extract and validate key fields
        vin = app_data.get('nsCoxVehicleIdentificationNumber', 'N/A')
        stock_number = app_data.get('nsCoxStockNumber', 'N/A')
        make = app_data.get('nsCoxVehicleMake', 'N/A')
        model = app_data.get('nsCoxVehicleModel', 'N/A')
        year = app_data.get('nsCoxVehicleYear', 'N/A')
        inventory_type = app_data.get('nsCoxInventoryType', 'N/A')
        
        # Validate VIN
        if vin == 'N/A' or not vin:
            validation_results['errors'].append('VIN is missing or empty')
            validation_results['is_valid'] = False
        
        # Validate stock number
        if stock_number == 'N/A' or not stock_number:
            validation_results['warnings'].append('Stock number is missing')
        
        # Check workflow state
        workflow_instance = app_data.get('znwWorkflowInstance', {})
        workflow_state = workflow_instance.get('WorkflowCurrentState', 'Unknown')
        if workflow_state != 'ACTIVESTATE':
            validation_results['warnings'].append(f'Vehicle not in active state: {workflow_state}')
        
        # Build cleaned data
        validation_results['cleaned_data'] = {
            'vin': vin,
            'stock_number': stock_number,
            'make': make,
            'model': model,
            'year': year,
            'inventory_type': inventory_type,
            'workflow_state': workflow_state
        }
        
        return validation_results
    
    def extract_vehicle_summary(self, vehicle_data: Dict[str, Any]) -> str:
        """
        Extract a summary string for vehicle display
        
        Args:
            vehicle_data: Raw vehicle data from API
            
        Returns:
            Formatted summary string
        """
        validation = self.validate_vehicle_data(vehicle_data)
        cleaned = validation['cleaned_data']
        
        summary = f"{cleaned['year']} {cleaned['make']} {cleaned['model']}"
        if cleaned['stock_number'] != 'N/A':
            summary += f" [Stock: {cleaned['stock_number']}]"
        if cleaned['vin'] != 'N/A':
            summary += f" [VIN: {cleaned['vin'][-6:]}...]"  # Show last 6 digits
        
        if validation['warnings']:
            summary += f" [Warnings: {len(validation['warnings'])}]"
        
        return summary
