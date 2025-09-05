#!/usr/bin/env python3
"""
Vendor Business Logic - Based on Customer Structure
Uses correct field names without appData prefix for filters
"""

from typing import Dict, List, Optional, Any
from datetime import datetime


class VendorBusinessLogic:
    """
    Business logic and validation rules for vendor operations
    Based on NextWorld API field format
    """
    
    def __init__(self):
        """Initialize business logic"""
        pass
    
    def build_active_vendor_filters(self, company_id=None, vendor_name=None, vendor_code=None, 
                                   primary_phone=None, primary_email=None, primary_address=None,
                                   include_company_filter=True):
        """
        Build filters for active vendor search with optional company and vendor info
        Uses direct field names (without appData prefix) as required by NextWorld API
        
        Args:
            company_id: Company UUID to filter by (optional)
            vendor_name: Vendor name to match (optional)
            vendor_code: Vendor code to match (optional)
            primary_phone: Phone number to match (optional)
            primary_email: Email to match (optional)
            primary_address: Address to match (optional)
            include_company_filter: Whether to include company filter (default True)
            
        Returns:
            Dictionary of filter conditions properly structured for NextWorld API
        """
        print(f"🔧 Building vendor filters:")
        print(f"   Company ID: {company_id}")
        print(f"   Vendor Name: {vendor_name}")
        print(f"   Vendor Code: {vendor_code}")
        print(f"   Primary Phone: {primary_phone}")
        print(f"   Primary Email: {primary_email}")
        print(f"   Primary Address: {primary_address}")
        print(f"   Include Company Filter: {include_company_filter}")
        
        # Build the filter conditions (using direct field names, not appData.Field)
        filter_conditions = []
        
        # Always filter for Organization contact type with vendor role
        filter_conditions.append({"ContactType": "Organization"})
        # Use $multi operator to find records where ContactRoleGrouping contains "SUPP" or "SUPPCONT"
        filter_conditions.append({"ContactRoleGrouping": {"$multi": ["SUPP", "SUPPCONT"]}})
        
        # Company filter - only if requested and provided
        if include_company_filter and company_id:
            filter_conditions.append({"Company": company_id})
            print(f"✅ Added company filter: {company_id}")
        elif not include_company_filter:
            print(f"🌐 Company filter disabled - searching all companies")
        
        # Vendor name filter - if available
        if vendor_name:
            filter_conditions.append({"Name": {"$contains": vendor_name}})
            print(f"✅ Added vendor name filter: {vendor_name}")
        
        # Vendor code filter - if available
        if vendor_code:
            filter_conditions.append({"VendorCode": vendor_code})
            print(f"✅ Added vendor code filter: {vendor_code}")
        
        # Primary phone filter - if available
        if primary_phone:
            filter_conditions.append({"PrimaryPhone": primary_phone})
            print(f"✅ Added phone filter: {primary_phone}")
        
        # Primary email filter - if available  
        if primary_email:
            filter_conditions.append({"PrimaryEmail": primary_email})
            print(f"✅ Added email filter: {primary_email}")
        
        # Primary address filter - if available
        if primary_address:
            # Use $contains for address matching since addresses can be complex
            filter_conditions.append({"PrimaryAddress": {"$contains": primary_address}})
            print(f"✅ Added address filter: {primary_address}")
        
        # Combine all conditions using $and
        if len(filter_conditions) > 1:
            final_filter = {"$and": filter_conditions}
        elif len(filter_conditions) == 1:
            final_filter = filter_conditions[0]
        else:
            # Fallback to basic vendor filter
            final_filter = {
                "$and": [
                    {"ContactType": "Organization"},
                    {"ContactRoleGrouping": {"$multi": ["SUPP", "SUPPCONT"]}}  # Multi-value search
                ]
            }
        
        print(f"🎯 Final filter structure: {final_filter}")
        return final_filter
    
    def build_vendor_search_by_name(self, vendor_name: str, company_id: Optional[str] = None):
        """
        Build filters specifically for vendor name search
        
        Args:
            vendor_name: Name to search for
            company_id: Optional company filter
            
        Returns:
            Dictionary of filter conditions
        """
        print(f"🔍 Building vendor name search:")
        print(f"   Vendor Name: {vendor_name}")
        print(f"   Company ID: {company_id}")
        
        conditions = [
            {"ContactType": "Organization"},
            {
                "$or": [
                    {"ContactRoleGrouping": "Vendor"},
                    {"ContactRoleGrouping": "Vendor Contact"}
                ]
            },
            {"Name": {"$contains": vendor_name}}
        ]
        
        if company_id:
            conditions.append({"Company": company_id})
        
        return {"$and": conditions}
    
    def build_all_companies_vendor_search(self, vendor_name: str = None, vendor_code: str = None):
        """
        Build filters for vendor search across ALL companies (no company filter)
        
        Args:
            vendor_name: Optional vendor name to search for
            vendor_code: Optional vendor code to search for
            
        Returns:
            Dictionary of filter conditions
        """
        print(f"🌐 Building all-companies vendor search:")
        print(f"   Vendor Name: {vendor_name}")
        print(f"   Vendor Code: {vendor_code}")
        
        conditions = [
            {"ContactType": "Organization"},
            {
                "$or": [
                    {"ContactRoleGrouping": "Vendor"},
                    {"ContactRoleGrouping": "Vendor Contact"}
                ]
            }
        ]
        
        if vendor_name:
            conditions.append({"Name": {"$contains": vendor_name}})
        
        if vendor_code:
            conditions.append({"VendorCode": vendor_code})
        
        if len(conditions) > 1:
            return {"$and": conditions}
        else:
            return conditions[0]
    
    def build_vendor_search_by_code(self, vendor_code: str, company_id: Optional[str] = None):
        """
        Build filters specifically for vendor code search
        
        Args:
            vendor_code: Vendor code to search for
            company_id: Optional company filter
            
        Returns:
            Dictionary of filter conditions
        """
        print(f"🔍 Building vendor code search:")
        print(f"   Vendor Code: {vendor_code}")
        print(f"   Company ID: {company_id}")
        
        conditions = [
            {"ContactType": "Organization"},
            {
                "$or": [
                    {"ContactRoleGrouping": "Vendor"},
                    {"ContactRoleGrouping": "Vendor Contact"}
                ]
            },
            {"VendorCode": vendor_code}
        ]
        
        if company_id:
            conditions.append({"Company": company_id})
        
        return {"$and": conditions}
    
    def validate_vendor_data(self, vendor_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and clean vendor data
        
        Args:
            vendor_data: Raw vendor data from API
            
        Returns:
            Dictionary with validation results
        """
        validation_results = {
            'is_valid': True,
            'warnings': [],
            'errors': [],
            'cleaned_data': {}
        }
        
        app_data = vendor_data.get('appData', {})
        
        # Extract and validate vendor name
        name_obj = app_data.get('Name', {})
        if isinstance(name_obj, dict):
            vendor_name = name_obj.get('NameName', 'Unknown Vendor')
        else:
            vendor_name = str(name_obj) if name_obj else 'Unknown Vendor'
        
        if vendor_name == 'Unknown Vendor':
            validation_results['warnings'].append('Vendor name not found')
        
        # Extract other key fields
        contact_type = app_data.get('ContactType', 'Unknown')
        vendor_code = app_data.get('VendorCode', 'N/A')
        company_id = app_data.get('Company', 'N/A')
        
        # Validate contact type
        if contact_type != 'Organization':
            validation_results['errors'].append(f'Invalid contact type: {contact_type} (expected Organization)')
            validation_results['is_valid'] = False
        
        # Check contact role grouping
        contact_role = app_data.get('ContactRoleGrouping', 'Unknown')
        if contact_role not in ['Vendor', 'Vendor Contact']:
            validation_results['warnings'].append(f'Unexpected contact role: {contact_role}')
        
        # Build cleaned data
        validation_results['cleaned_data'] = {
            'vendor_name': vendor_name,
            'contact_type': contact_type,
            'contact_role': contact_role,
            'vendor_code': vendor_code,
            'company_id': company_id,
            'raw_name_obj': name_obj
        }
        
        return validation_results
    
    def extract_vendor_summary(self, vendor_data: Dict[str, Any]) -> str:
        """
        Extract a summary string for vendor display
        
        Args:
            vendor_data: Raw vendor data from API
            
        Returns:
            Formatted summary string
        """
        validation = self.validate_vendor_data(vendor_data)
        cleaned = validation['cleaned_data']
        
        summary = f"Vendor: {cleaned['vendor_name']}"
        if cleaned['contact_role'] != 'Unknown':
            summary += f" ({cleaned['contact_role']})"
        if cleaned['vendor_code'] != 'N/A':
            summary += f" [Code: {cleaned['vendor_code']}]"
        
        if validation['warnings']:
            summary += f" [Warnings: {len(validation['warnings'])}]"
        
        return summary

    def build_vendor_search_with_contact_info(self, company_id=None, primary_phone=None, 
                                             primary_email=None, primary_address=None):
        """
        Build filters for vendor search using primary contact information
        Similar to customer integration approach
        
        Args:
            company_id: Company UUID to filter by (optional)
            primary_phone: Phone number to match (optional)
            primary_email: Email to match (optional) 
            primary_address: Address to match (optional)
            
        Returns:
            Dictionary of filter conditions properly structured for NextWorld API
        """
        print(f"🔍 Building vendor search with contact info:")
        print(f"   Company ID: {company_id}")
        print(f"   Primary Phone: {primary_phone}")
        print(f"   Primary Email: {primary_email}")
        print(f"   Primary Address: {primary_address}")
        
        return self.build_active_vendor_filters(
            company_id=company_id,
            primary_phone=primary_phone,
            primary_email=primary_email,
            primary_address=primary_address,
            include_company_filter=(company_id is not None)
        )
