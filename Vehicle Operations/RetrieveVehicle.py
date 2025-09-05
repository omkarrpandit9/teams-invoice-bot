#!/usr/bin/env python3
"""
Vehicle Retrieval Module
========================

This module provides methods to retrieve vehicle information from the Cox Vehicle API.
All configuration is loaded dynamically from the configuration system - no hardcoded values.

Features:
- Dynamic configuration loading
- Command-line interface
- Comprehensive error handling
- Clean output formatting
- No hardcoded credentials or IDs

Usage:
    python RetrieveVehicle.py <vehicle_id> [environment] [company]
    
Examples:
    python RetrieveVehicle.py 9dac4c9e-a3d5-4b6b-b72e-dc9cf1a20ee7
    python RetrieveVehicle.py vehicle_id E2ENext Nissan
"""

import json
# Optional requests import for environments without external libraries
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    # Create a minimal requests module substitute to prevent import errors
    class FakeRequests:
        class exceptions:
            Timeout = Exception
            RequestException = Exception
        
        @staticmethod
        def get(*args, **kwargs):
            raise Exception("requests library not available")
        
        @staticmethod
        def put(*args, **kwargs):
            raise Exception("requests library not available")
    
    requests = FakeRequests()
import sys
import os
from datetime import datetime, timezone

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'AuthAndEnvironments'))

from AuthAndEnvironments.AuthAndEnvironment import (
    authenticate_api_for_environment,
    get_api_configuration
)
from AuthAndEnvironments.CurrentConfiguration import get_defaults

def retrieve_vehicle_by_logic_block(vehicle_nw_id: str, environment: str = None, company: str = None):
    """
    Retrieve a vehicle by its nwId using nsCoxVehicleAPI:execute endpoint
    
    Args:
        vehicle_nw_id: The nwId of the vehicle to retrieve
        environment: Environment to use (defaults to current configuration)
        company: Company to use (defaults to current configuration)
        
    Returns:
        dict: API response with vehicle details or None if failed
    """
    # Check for quiet mode
    quiet_mode = os.getenv('COX_API_QUIET_MODE', 'false').lower() == 'true'
    
    # Get defaults from current configuration if not provided
    if environment is None or company is None:
        defaults = get_defaults()
        environment = environment or defaults["environment"]
        company = company or defaults["company"]
    
    if not quiet_mode:
        print(f"=== Retrieving Vehicle by ID ===")
        print(f"Vehicle nwId: {vehicle_nw_id}")
        print(f"Environment: {environment}")
        print(f"Company: {company}")
    
    # Step 1: Authenticate
    if not quiet_mode:
        print(f"\n1. Authenticating with {environment}...")
    access_token = authenticate_api_for_environment(environment)
    if not access_token:
        if not quiet_mode:
            print(f"✗ Authentication failed for {environment}")
        return None
    
    if not quiet_mode:
        print(f"✓ Authentication successful")
    
    # Step 2: Get API configuration
    if not quiet_mode:
        print(f"\n2. Getting API configuration...")
    config = get_api_configuration(environment, company)
    
    if not quiet_mode:
        print(f"✓ Configuration loaded:")
        print(f"  Base URL: {config['base_url']}")
        print(f"  Company: {config['company']}")
        print(f"  CoOrg ID: {config['cooorg_id']}")
    
    # Step 3: Prepare the API request
    if not quiet_mode:
        print(f"\n3. Preparing API request...")
    
    # Construct the API endpoint
    api_endpoint = f"{config['base_url']}/v2/LogicBlocks/nsCoxVehicleAPI:execute"
    
    # Prepare headers
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json',
        'CoOrgId': config['cooorg_id']
    }
    
    # Prepare request body
    request_body = {
        "records": [
            {
                "appData": {
                    "nsCoxPartnerDealerId": config['cooorg_id'],
                    "nsCoxVehiclenwId": vehicle_nw_id
                }
            }
        ],
        "createContainer": True,
        "commitContainer": True,
        "containerPerRecord": False,
        "containerType": "DEFAULT",
        "logicBlocks": [
            {
                "logicBlockName": "nsCoxRetrieveSingleVehicleById"
            }
        ]
    }
    
    if not quiet_mode:
        print(f"✓ Request prepared:")
        print(f"  Endpoint: {api_endpoint}")
        print(f"  Headers: Authorization: Bearer {access_token[:20]}...")
        print(f"  CoOrg ID: {config['cooorg_id']}")
        print(f"  Vehicle nwId: {vehicle_nw_id}")
        print(f"  Logic Block: nsCoxRetrieveSingleVehicleById")
    
    # Step 4: Make the API request
    if not quiet_mode:
        print(f"\n4. Making API request...")
    
    try:
        response = requests.put(
            api_endpoint,
            headers=headers,
            json=request_body,
            timeout=30
        )
        
        if not quiet_mode:
            print(f"✓ Request sent")
            print(f"  Response Status: {response.status_code}")
            print(f"  Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            response_data = response.json()
            if not quiet_mode:
                print(f"✓ Request successful!")
                
                # Log detailed response to file for download artifacts
                from datetime import datetime, timezone
                
                # Write detailed response to file instead of console
                timestamp = datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')
                filename = f"vehicle_retrieval_response_{timestamp}.json"
                with open(filename, 'w') as f:
                    json.dump(response_data, f, indent=2, default=str)
                print(f"  Detailed response saved to: {filename}")
            
            return response_data
        else:
            if not quiet_mode:
                print(f"✗ Request failed with status {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"Error response: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"Error response (raw): {response.text}")
            return None
            
    except requests.exceptions.Timeout:
        if not quiet_mode:
            print(f"✗ Request timed out")
        return None
    except requests.exceptions.RequestException as e:
        if not quiet_mode:
            print(f"✗ Request error: {str(e)}")
        return None
    except Exception as e:
        if not quiet_mode:
            print(f"✗ Unexpected error: {str(e)}")
        return None

# Backwards compatibility alias
retrieve_vehicle_by_id = retrieve_vehicle_by_logic_block

def retrieve_vehicle_from_table(vehicle_nw_id: str, environment: str = None, company: str = None):
    """
    Retrieve a vehicle record directly from the nsCoxVehicleAddEdit table
    This provides access to the complete table record including workflow instance data
    
    Args:
        vehicle_nw_id: The nwId of the vehicle to retrieve
        environment: Environment to use (defaults to current configuration)
        company: Company to use (defaults to current configuration)
        
    Returns:
        dict: Complete vehicle table record with workflow information or None if failed
    """
    # Check for quiet mode
    quiet_mode = os.getenv('COX_API_QUIET_MODE', 'false').lower() == 'true'
    
    # Get defaults from current configuration if not provided
    if environment is None or company is None:
        defaults = get_defaults()
        environment = environment or defaults["environment"]
        company = company or defaults["company"]
    
    if not quiet_mode:
        print(f"=== Retrieving Vehicle from Table ===")
        print(f"Vehicle nwId: {vehicle_nw_id}")
        print(f"Environment: {environment}")
        print(f"Company: {company}")
    
    # Step 1: Authenticate
    if not quiet_mode:
        print(f"\n1. Authenticating with {environment}...")
    access_token = authenticate_api_for_environment(environment)
    if not access_token:
        if not quiet_mode:
            print(f"✗ Authentication failed for {environment}")
        return None
    
    if not quiet_mode:
        print(f"✓ Authentication successful")
    
    # Step 2: Get API configuration
    if not quiet_mode:
        print(f"\n2. Getting API configuration...")
    config = get_api_configuration(environment, company)
    
    if not quiet_mode:
        print(f"✓ Configuration loaded:")
        print(f"  Base URL: {config['base_url']}")
        print(f"  Company: {config['company']}")
        print(f"  CoOrg ID: {config['cooorg_id']}")
    
    # Step 3: Prepare the table API request
    if not quiet_mode:
        print(f"\n3. Preparing table API request...")
    
    # Construct the direct table endpoint
    api_endpoint = f"{config['base_url']}/v2/data/nsCoxVehicleAddEdit/{vehicle_nw_id}"
    
    # Prepare headers
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
    
    if not quiet_mode:
        print(f"✓ Table request prepared:")
        print(f"  Endpoint: {api_endpoint}")
        print(f"  Headers: Authorization: Bearer {access_token[:20]}...")
        print(f"  Method: Direct table record access")
    
    # Step 4: Make the table API request
    if not quiet_mode:
        print(f"\n4. Making table API request...")
    
    try:
        response = requests.get(
            api_endpoint,
            headers=headers,
            timeout=30
        )
        
        if not quiet_mode:
            print(f"✓ Request sent")
            print(f"  Response Status: {response.status_code}")
        
        if response.status_code == 200:
            response_data = response.json()
            if not quiet_mode:
                print(f"✓ Table request successful!")
                
                # Analyze the data for workflow information
                data = response_data.get('Data', {})
                if 'records' in data and len(data['records']) > 0:
                    vehicle_record = data['records'][0]
                    app_data = vehicle_record.get('appData', {})
                    
                    # Look for workflow instance data
                    workflow_instance = app_data.get('znwWorkflowInstance', {})
                    if workflow_instance:
                        print(f"✓ Workflow instance found:")
                        print(f"  Current State: {workflow_instance.get('WorkflowCurrentState', 'N/A')}")
                        print(f"  State Type: {workflow_instance.get('WorkflowCurrentStateType', 'N/A')}")
                        print(f"  Action Label: {workflow_instance.get('WorkflowActionLabel', 'N/A')}")
                    else:
                        print(f"! No workflow instance found in table record")
                    
                    # Show key vehicle info
                    print(f"\n=== Table Vehicle Information ===")
                    print(f"  VIN: {app_data.get('nsCoxVehicleIdentificationNumber', 'N/A')}")
                    print(f"  Stock Number: {app_data.get('nsCoxStockNumber', 'N/A')}")
                    print(f"  Make: {app_data.get('nsCoxVehicleMake', 'N/A')}")
                    print(f"  Year: {app_data.get('nsCoxVehicleYear', 'N/A')}")
                else:
                    print(f"! No records found in table response")
            
            return response_data
        else:
            if not quiet_mode:
                print(f"✗ Table request failed with status {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"Error response: {json.dumps(error_data, indent=2)}")
                except:
                    print(f"Error response (raw): {response.text}")
            return None
            
    except requests.exceptions.Timeout:
        if not quiet_mode:
            print(f"✗ Request timed out")
        return None
    except requests.exceptions.RequestException as e:
        if not quiet_mode:
            print(f"✗ Request error: {str(e)}")
        return None
    except Exception as e:
        if not quiet_mode:
            print(f"✗ Unexpected error: {str(e)}")
        return None

def retrieve_vehicles_simplified():
    """
    Simplified vehicle retrieval using nsCoxVehicleAddEdit table with dedicated business logic and request builder
    Uses the same pattern as retrieveCustomer.py with proper authentication and filtering
    """
    print(f"\n{'='*80}")
    print(f"🚗 NEXTWORLD VEHICLE RETRIEVAL - SIMPLIFIED APPROACH")
    print(f"{'='*80}")
    
    try:
        # Add current directory to path for local imports
        current_dir = os.path.dirname(os.path.abspath(__file__))
        if current_dir not in sys.path:
            sys.path.append(current_dir)
        
        # Import our business logic and request builder modules
        from vehicle_business_logic import VehicleBusinessLogic  
        from vehicle_request_builder import VehicleRequestBuilder
        from AuthAndEnvironments.CurrentConfiguration import get_current_environment
        
        # Get current environment
        current_env = get_current_environment()
        print(f"🌐 Environment: {current_env}")
        
        # Authenticate
        access_token = authenticate_api_for_environment(current_env)
        if not access_token:
            print(f"❌ Authentication failed for environment: {current_env}")
            return None
        
        print(f"✅ Authentication successful - Token: {access_token[:20]}...")
        
        # Get API configuration
        api_config = get_api_configuration(current_env)
        if not api_config:
            print("❌ Failed to get API configuration")
            return None
        
        print(f"🔧 Base URL: {api_config['base_url']}")
        print(f"🏢 CoOrg ID: {api_config['cooorg_id']}")
        
        # Convert to the format expected by VehicleRequestBuilder
        builder_config = {
            'api_base_url': api_config['base_url'],
            'organization_id': api_config['cooorg_id']
        }
        
        # Initialize business logic and request builder
        vehicle_logic = VehicleBusinessLogic()
        request_builder = VehicleRequestBuilder(builder_config)
        
        # Set up session like retrieveCustomer.py
        session = requests.Session()
        session.headers.update({
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        session.timeout = 30
        
        # Build filters using business logic (no inventory types filter)
        vehicle_filters = vehicle_logic.build_all_active_vehicles_search()
        
        # Build request using request builder (fetch only 1 vehicle for testing)
        search_request = request_builder.build_vehicle_search_request(
            filter_conditions=vehicle_filters,
            fields_to_select=request_builder.get_essential_vehicle_fields(),
            page_size=1,
            page_index=0
        )
        
        # Log request details for debugging
        request_builder.log_request_details(search_request, "Vehicle Search")
        
        # Make API call using same pattern as customer operation
        print(f"\n🎯 Making API call:")
        print(f"URL: {search_request['url']}")
        
        response = session.post(
            url=search_request['url'],
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
                "CoOrgId": api_config["cooorg_id"]
            },
            json=search_request['body'],
            timeout=30
        )
        
        print(f"\n📡 API Response:")
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"\n🔍 DETAILED RESPONSE ANALYSIS:")
                print(f"Raw response keys: {list(data.keys())}")
                print(f"Full response: {data}")
                
                # Extract results with correct response structure - NextWorld uses 'Data.records'
                data_section = data.get('Data', {})
                results = data_section.get('records', [])
                page_data = data_section.get('pageData', {})
                total_count = page_data.get('total', 0)
                
                print(f"\n✅ SUCCESS!")
                print(f"📊 Results: {len(results)} vehicles found")
                print(f"📈 Total Count: {total_count}")
                print(f"📄 Page Data: {page_data}")
                
                # Check if there's any data at all
                if len(results) == 0:
                    print(f"\n⚠️ ZERO RESULTS INVESTIGATION:")
                    print(f"   - API call successful but no vehicles returned")
                    print(f"   - This could mean:")
                    print(f"     1. No vehicles exist in nsCoxVehicleAddEdit table")
                    print(f"     2. No vehicles match the filter criteria")
                    print(f"     3. Different field names or values needed")
                    
                    # Check if there are other fields in the response that might indicate issues
                    for key, value in data.items():
                        if key not in ['data', 'totalCount', 'pageCount']:
                            print(f"   - Additional response field '{key}': {value}")
                else:
                    # Display first few vehicles using business logic
                    print(f"\n🚗 Vehicle Details:")
                    print(f"{'='*60}")
                    
                    for i, vehicle in enumerate(results[:5]):  # Show first 5
                        print(f"\n🚙 Vehicle {i+1} Raw Data:")
                        print(f"   Raw vehicle object: {vehicle}")
                        
                        validation = vehicle_logic.validate_vehicle_data(vehicle)
                        summary = vehicle_logic.extract_vehicle_summary(vehicle)
                        
                        print(f"   Summary: {summary}")
                        
                        if validation['warnings']:
                            print(f"   ⚠️ Warnings: {', '.join(validation['warnings'])}")
                        
                        if validation['errors']:
                            print(f"   ❌ Errors: {', '.join(validation['errors'])}")
                            
                        # Show key details
                        cleaned = validation['cleaned_data']
                        print(f"   📋 Cleaned Details:")
                        print(f"      VIN: {cleaned['vin']}")
                        print(f"      Stock: {cleaned['stock_number']}")
                        print(f"      Type: {cleaned['inventory_type']}")
                        print(f"      State: {cleaned['workflow_state']}")
                        
                return data
                
            except json.JSONDecodeError as e:
                print(f"\n❌ JSON DECODE ERROR: {str(e)}")
                print(f"Raw response text: {response.text}")
                return None
            except Exception as e:
                print(f"\n❌ RESPONSE PROCESSING ERROR: {str(e)}")
                print(f"Raw response text: {response.text}")
                return None
            
        else:
            print(f"\n❌ API Error:")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"\n💥 Exception occurred: {str(e)}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return None

def main():
    """
    Main function to test simplified vehicle retrieval
    """
    print("=== Cox Vehicle API - Simplified Vehicle Retrieval ===")
    print(f"Timestamp: {datetime.now(timezone.utc).isoformat()}")
    
    result = retrieve_vehicles_simplified()
    if result:
        print("\n✓ Simplified vehicle retrieval completed successfully!")
    else:
        print("\n✗ Simplified vehicle retrieval failed")

if __name__ == "__main__":
    main()
