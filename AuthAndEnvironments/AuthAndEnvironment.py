import json
import base64
import os
from typing import Dict, Optional

# Optional import for HTTP requests
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

from .config import (
    API_CONFIG, 
    ENVIRONMENT_CONFIG, 
    get_environment_config, 
    get_api_config, 
    get_environment_variables,
    get_base_url,
    get_cooorg_id,
    get_available_companies,
    get_environment_summary,
    list_available_environments,
    switch_default_environment,
    DEFAULT_ENVIRONMENT
)


def get_api_configuration(env_name=None, company=None):
    """
    Get complete API configuration for making API calls
    
    Args:
        env_name: Environment name (defaults to current default)
        company: Company name (defaults to default company for environment)
        
    Returns:
        Dictionary with complete API configuration
    """
    # If no environment specified, get from current configuration
    if env_name is None:
        from .CurrentConfiguration import get_defaults
        defaults = get_defaults()
        env_name = defaults["environment"]
    
    env_summary = get_environment_summary(env_name)
    
    if company is None:
        company = env_summary['default_company']
    
    cooorg_id = get_cooorg_id(env_name, company)
    
    return {
        "environment": env_summary['environment'],
        "base_url": env_summary['base_url'],
        "company": company,
        "cooorg_id": cooorg_id,
        "auth_endpoint": env_summary['auth_endpoint'],
        "description": env_summary['description']
    }


def create_vehicle(access_token, base_url, cooorg_id, vin, stock_number):
    """
    Create a vehicle using the API
    Args:
        access_token (str): JWT access token
        base_url (str): API base URL
        cooorg_id (str): Company organization ID
        vin (str): Vehicle VIN
        stock_number (str): Vehicle stock number
    Returns:
        dict: Created vehicle data or None if failed
    """
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json',
        'CoOrgId': cooorg_id
    }
    
    vehicle_data = {
        'vin': vin,
        'stockNumber': stock_number,
        'status': 'Available',
        'year': 2024,
        'make': 'Toyota',
        'model': 'Camry',
        'trim': 'LE',
        'color': 'Silver',
        'mileage': 0,
        'price': 25000.00,
        'description': f'Vehicle created via API - {stock_number}'
    }
    
    try:
        url = f"{base_url}/api/v1/vehicles"
        response = requests.post(url, json=vehicle_data, headers=headers)
        
        if response.status_code in [200, 201]:
            return response.json()
        else:
            print(f"Failed to create vehicle: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"Error creating vehicle: {str(e)}")
        return None


def get_vehicle_details(access_token, base_url, cooorg_id, vehicle_id):
    """
    Get vehicle details by ID
    Args:
        access_token (str): JWT access token
        base_url (str): API base URL
        cooorg_id (str): Company organization ID
        vehicle_id (str): Vehicle ID
    Returns:
        dict: Vehicle details or None if failed
    """
    headers = {
        'Authorization': f'Bearer {access_token}',
        'CoOrgId': cooorg_id
    }
    
    try:
        url = f"{base_url}/api/v1/vehicles/{vehicle_id}"
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Failed to get vehicle details: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"Error getting vehicle details: {str(e)}")
        return None


def update_vehicle(access_token, base_url, cooorg_id, vehicle_id, update_data):
    """
    Update vehicle information
    Args:
        access_token (str): JWT access token
        base_url (str): API base URL
        cooorg_id (str): Company organization ID
        vehicle_id (str): Vehicle ID
        update_data (dict): Data to update
    Returns:
        dict: Updated vehicle data or None if failed
    """
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json',
        'CoOrgId': cooorg_id
    }
    
    try:
        url = f"{base_url}/api/v1/vehicles/{vehicle_id}"
        response = requests.patch(url, json=update_data, headers=headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Failed to update vehicle: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"Error updating vehicle: {str(e)}")
        return None


def delete_vehicle(access_token, base_url, cooorg_id, vehicle_id):
    """
    Delete a vehicle
    Args:
        access_token (str): JWT access token
        base_url (str): API base URL
        cooorg_id (str): Company organization ID
        vehicle_id (str): Vehicle ID
    Returns:
        bool: True if successful, False otherwise
    """
    headers = {
        'Authorization': f'Bearer {access_token}',
        'CoOrgId': cooorg_id
    }
    
    try:
        url = f"{base_url}/api/v1/vehicles/{vehicle_id}"
        response = requests.delete(url, headers=headers)
        
        if response.status_code in [200, 204]:
            return True
        else:
            print(f"Failed to delete vehicle: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"Error deleting vehicle: {str(e)}")
        return False

def show_environment_info():
    """
    Display information about available environments and current configuration
    """
    print("=== Environment Configuration ===")
    print(f"Current Default Environment: {DEFAULT_ENVIRONMENT}")
    
    # Get comprehensive environment summary
    env_summary = get_environment_summary()
    
    print(f"Current Configuration:")
    print(f"  auth_endpoint: {env_summary['auth_endpoint']}")
    print(f"  base_url: {env_summary['base_url']}")
    print(f"  default_company: {env_summary['default_company']}")
    print(f"  default_cooorg_id: {env_summary['default_cooorg_id']}")
    print(f"  description: {env_summary['description']}")
    
    print(f"\nAvailable Companies:")
    for company in env_summary['available_companies']:
        cooorg_id = env_summary['all_cooorg_ids'][company]
        marker = " (DEFAULT)" if company == env_summary['default_company'] else ""
        print(f"  - {company}: {cooorg_id}{marker}")
    
    print(f"\nAll Available Environments:")
    for env_name in ['RPDevPartner', 'E2ENext', 'Production']:
        env_info = get_environment_summary(env_name)
        marker = " (CURRENT)" if env_name == DEFAULT_ENVIRONMENT else ""
        print(f"  - {env_name}: {env_info['description']}{marker}")
        print(f"    Base URL: {env_info['base_url']}")
        print(f"    Default Company: {env_info['default_company']} ({env_info['default_cooorg_id']})")
        print(f"    Available Companies: {', '.join(env_info['available_companies'])}")
    
    print("=" * 50)

def authenticate_api_for_environment(env_name: str = None) -> Optional[str]:
    """
    Authenticate with the API for a specific environment
    
    Args:
        env_name: Environment name (defaults to current default)
        
    Returns:
        Authentication token if successful, None otherwise
    """
    if not REQUESTS_AVAILABLE:
        print("❌ Error: requests library not available. Cannot authenticate with API.")
        return None
        
    try:
        # If no environment specified, get from current configuration
        if env_name is None:
            from .CurrentConfiguration import get_defaults
            defaults = get_defaults()
            env_name = defaults["environment"]
        
        # Get configuration for specific environment
        api_config = get_api_config(env_name)
        env_vars = get_environment_variables(env_name)
        
        # Get configuration
        endpoint = api_config["auth_endpoint"]
        username = api_config["username"]
        password = api_config["password"]
        
        # Create basic auth header
        credentials = f"{username}:{password}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        # Set up headers
        headers = {
            "Authorization": f"Basic {encoded_credentials}",
            "Content-Type": "application/json"
        }
        
        # Create request body with environment variables
        request_body = {
            "Lifecycle": env_vars["Lifecycle"],
            "Environment": env_vars["Environment"],
            "Tenant": env_vars["Tenant"]
        }
        
        # Make the API call
        response = requests.post(
            endpoint,
            headers=headers,
            json=request_body,
            timeout=30
        )
        
        if response.status_code == 200:
            response_data = response.json()
            access_token = response_data.get('access_token')
            
            if access_token:
                # Only print if not in quiet mode
                if os.getenv('COX_API_QUIET_MODE', 'false').lower() != 'true':
                    print(f"✓ Authentication successful for {env_name or DEFAULT_ENVIRONMENT}")
                return access_token
            else:
                if os.getenv('COX_API_QUIET_MODE', 'false').lower() != 'true':
                    print(f"✗ No access_token found in response for {env_name or DEFAULT_ENVIRONMENT}")
                return None
        else:
            if os.getenv('COX_API_QUIET_MODE', 'false').lower() != 'true':
                print(f"✗ Authentication failed for {env_name or DEFAULT_ENVIRONMENT}: {response.status_code}")
            return None
            
    except Exception as e:
        if os.getenv('COX_API_QUIET_MODE', 'false').lower() != 'true':
            print(f"✗ Authentication error for {env_name or DEFAULT_ENVIRONMENT}: {str(e)}")
        return None

def authenticate_api() -> Optional[str]:
    """
    Authenticate with the API using the default environment
    
    Returns:
        Authentication token if successful, None otherwise
    """
    if not REQUESTS_AVAILABLE:
        print("❌ Error: requests library not available. Cannot authenticate with API.")
        return None
    return authenticate_api_for_environment()






