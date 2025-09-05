#!/usr/bin/env python3
"""
Static Configuration Module for Cox Vehicle API
==============================================

This module contains ALL AVAILABLE environments and setup information.
This is the STATIC configuration store - like your Postman environment variables collection.

DO NOT CHANGE the active environment here - use CurrentConfiguration.py for that.
This file stores ALL possible environments and their configurations.

🔐 SECURITY NOTICE:
All credentials are loaded from environment variables or local config files.
Never commit real credentials to this file.

Structure:
- ENVIRONMENTS: Dictionary containing all available environments with their full configuration
- Helper functions: For accessing configuration data
- DEFAULT_ENVIRONMENT: Fallback environment (not the active one - see CurrentConfiguration.py)

Environment Variables Expected:
- COX_API_USERNAME: Your API username
- COX_API_PASSWORD: Your API password
"""

import os
from typing import Dict, Any, Optional

# =============================================================================
# CREDENTIAL MANAGEMENT
# =============================================================================

def _get_credentials() -> Dict[str, str]:
    """
    Get API credentials from environment variables or local config
    
    Returns:
        Dictionary with username and password
        
    Raises:
        ValueError: If credentials are not found
    """
    # Try environment variables first
    username = os.getenv('COX_API_USERNAME')
    password = os.getenv('COX_API_PASSWORD')
    
    # Try local config file (gitignored)
    if not username or not password:
        try:
            from .local_config import CREDENTIALS
            username = username or CREDENTIALS.get('username')
            password = password or CREDENTIALS.get('password')
        except ImportError:
            pass
    
    # Check for user-specific config
    if not username or not password:
        try:
            from .user_config import USERNAME, PASSWORD
            username = username or USERNAME
            password = password or PASSWORD
        except ImportError:
            pass
    
    if not username or not password:
        raise ValueError(
            "Cox API credentials not found. Please set:\n"
            "  Environment variables: COX_API_USERNAME, COX_API_PASSWORD\n"
            "  OR create local_config.py with CREDENTIALS dict\n"
            "  OR create user_config.py with USERNAME, PASSWORD constants"
        )
    
    return {
        'username': username,
        'password': password
    }

# =============================================================================
# STATIC ENVIRONMENT CONFIGURATIONS
# =============================================================================
# This stores ALL available environments with their complete configuration
# DO NOT change the active environment here - use CurrentConfiguration.py

def _build_environments() -> Dict[str, Dict[str, Any]]:
    """
    Build environment configurations with credentials loaded securely
    
    Returns:
        Dictionary of environment configurations
    """
    try:
        creds = _get_credentials()
    except ValueError:
        # If no credentials found, return environments without auth info
        # This allows the config to load for inspection, but auth will fail
        creds = {'username': None, 'password': None}
    
    return {
        "RPDevPartner": {
            "auth_endpoint": "https://auth.releasepipeline.nextworld.net/v2/Authenticate/Tokens",
            "username": creds['username'],
            "password": creds['password'],
            "lifecycle": "base",
            "environment": "25.1RPDevPartner",
            "tenant": "coxauto_test",
            "base_url": "https://api-nw251rpdevpartner.releasepipeline.nextworld.net",
            "default_company": "Chevrolet",
            "companies": {
                "Chevrolet": {
                    "CoOrgId": "dae15685-890c-481a-8860-ae5a57b2cf84",
                    "nwId": "ef7f8d3a-5783-11ec-a4ce-0a7af3917db3"
                },
                "Ford": {
                    "CoOrgId": "CoOrgTestId1",
                    "nwId": "f5e90c04-5784-11ec-a4f5-0a7af3917db3"
                },
                "Nissan": {
                    "CoOrgId": "CoOrgTestId_DMSplusDedicated2",
                    "nwId": "2898f9e0-fee4-11ed-8dcb-6ba708d62642"
                }
            },
            "description": "Release Pipeline Dev Partner Environment"
        },
        "E2ENext": {
            "auth_endpoint": "https://auth.releasepipeline.nextworld.net/v2/Authenticate/Tokens",
            "username": creds['username'],
            "password": creds['password'],
            "lifecycle": "base",
            "environment": "E2ENext",
            "tenant": "main",
            "base_url": "https://api-nw251coxintnext.releasepipeline.nextworld.net",
            "default_company": "Nissan",
            "companies": {
                "Chevrolet": {
                    "CoOrgId": "CoOrgTestId_DMSplus_E2E_Next_D_1",
                    "nwId": "32474e94-cd8c-11ed-8f8f-a3487913dd7a"
                },
                "Ford": {
                    "CoOrgId": "CoOrgTestId_DMSplus_E2E_Next_D_2",
                    "nwId": "69b15aba-cd90-11ed-8ebd-f562d92ec304"
                },
                "Nissan": {
                    "CoOrgId": "CoOrgTestId_DMSplus_E2E_Next_D_3",
                    "nwId": "505c4bfa-f104-11ed-892f-0d75d66845d9"
                }
            },
            "description": "E2E Next Environment"
        },
        "TestPartner": {
            "auth_endpoint": "https://auth.releasepipeline.nextworld.net/v2/Authenticate/Tokens",
            "username": creds['username'],
            "password": creds['password'],
            "lifecycle": "base",
            "environment": "25.1TestPartner",
            "tenant": "coxauto_testauto",
            "base_url": "https://api-nw251test.releasepipeline.nextworld.net",
            "default_company": "Chevrolet",
            "companies": {
                "Chevrolet": {
                    "CoOrgId": "CoOrgTestId_DMSGENERAL202",
                    "nwId": "62c4f956-bb73-11ee-80e2-6fb83f9ab52b"
                },
                "Stellantis": {
                    "CoOrgId": "CoOrgTestId_DMSplusOEMStellantis",
                    "nwId": "6d4ff2b6-b481-47ea-af76-f8ff513d23af"
                }
            },
            "description": "Test Partner Environment for pre-production patch verification"
        },
        "Production": {
            "auth_endpoint": "https://auth.dmsplus.coxautoinc.com/v2/Authenticate/Tokens",
            "username": creds['username'],
            "password": creds['password'],
            "lifecycle": "base",
            "environment": "PaulMillerTest",
            "tenant": "paulmiller",
            "base_url": "https://api-nw251-virginia-1-a.dmsplus.coxautoinc.com",
            "default_company": "Nissan",
            "companies": {
                "Nissan": {
                    "CoOrgId": "CoOrgTestId_DMSplusPrelive5",
                    "nwId": "78f96ed0-97bb-43bd-853b-ebc3573b3929"
                }
            },
            "description": "Production Environment"
        }
    }

# Build environments dynamically
ENVIRONMENTS = _build_environments()

# =============================================================================
# FALLBACK CONFIGURATION
# =============================================================================
# This is a fallback default - the ACTIVE environment is controlled by CurrentConfiguration.py
# This is used when no environment is specified in function calls

DEFAULT_ENVIRONMENT = "RPDevPartner"

# =============================================================================
# ENHANCED STATIC CONFIGURATION ACCESS FUNCTIONS
# =============================================================================
# These functions provide access to the static configuration data

def get_environment_config(env_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Get configuration for a specific environment
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        
    Returns:
        Dictionary with environment configuration
        
    Raises:
        ValueError: If environment is not found
    """
    if env_name is None:
        env_name = DEFAULT_ENVIRONMENT
    
    if env_name not in ENVIRONMENTS:
        available = list(ENVIRONMENTS.keys())
        raise ValueError(f"Environment '{env_name}' not found. Available: {available}")
    
    return ENVIRONMENTS[env_name]

def get_all_environments() -> Dict[str, str]:
    """
    Get all available environments with descriptions
    
    Returns:
        Dictionary mapping environment names to descriptions
    """
    return {name: config["description"] for name, config in ENVIRONMENTS.items()}

def get_environment_companies(env_name: Optional[str] = None) -> Dict[str, Dict[str, str]]:
    """
    Get all companies available in an environment
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        
    Returns:
        Dictionary of companies with their CoOrgId and nwId
    """
    env_config = get_environment_config(env_name)
    return env_config["companies"]

def get_company_info(env_name: Optional[str] = None, company: Optional[str] = None) -> Dict[str, str]:
    """
    Get company information for a specific environment/company combination
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        company: Company name (defaults to environment's default company)
        
    Returns:
        Dictionary with CoOrgId and nwId
        
    Raises:
        ValueError: If environment or company is not found
    """
    env_config = get_environment_config(env_name)
    
    if company is None:
        company = env_config["default_company"]
    
    if company not in env_config["companies"]:
        available = list(env_config["companies"].keys())
        raise ValueError(f"Company '{company}' not found in {env_name}. Available: {available}")
    
    return env_config["companies"][company]

def get_cooorg_id(env_name: Optional[str] = None, company: Optional[str] = None) -> str:
    """
    Get CoOrgId for a specific environment/company combination
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        company: Company name (defaults to environment's default company)
        
    Returns:
        CoOrgId string
    """
    company_info = get_company_info(env_name, company)
    return company_info["CoOrgId"]

def get_nw_id(env_name: Optional[str] = None, company: Optional[str] = None) -> str:
    """
    Get nwId for a specific environment/company combination
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        company: Company name (defaults to environment's default company)
        
    Returns:
        nwId string
    """
    company_info = get_company_info(env_name, company)
    return company_info["nwId"]

def validate_environment_company(env_name: str, company: str) -> tuple[bool, str, Optional[Dict[str, Any]]]:
    """
    Validate a specific environment/company combination
    
    Args:
        env_name: Environment name
        company: Company name
        
    Returns:
        Tuple of (is_valid, error_message, config_dict)
    """
    try:
        env_config = get_environment_config(env_name)
        company_info = get_company_info(env_name, company)
        
        config_dict = {
            "environment": env_name,
            "company": company,
            "base_url": env_config["base_url"],
            "auth_endpoint": env_config["auth_endpoint"],
            "cooorg_id": company_info["CoOrgId"],
            "nw_id": company_info["nwId"],
            "lifecycle": env_config["lifecycle"],
            "tenant": env_config["tenant"]
        }
        
        return True, "Valid configuration", config_dict
        
    except ValueError as e:
        return False, str(e), None
    except Exception as e:
        return False, f"Configuration error: {str(e)}", None

def get_all_valid_combinations() -> list[Dict[str, Any]]:
    """
    Get all valid environment/company combinations
    
    Returns:
        List of dictionaries with all valid combinations
    """
    combinations = []
    
    for env_name, env_config in ENVIRONMENTS.items():
        for company_name, company_info in env_config["companies"].items():
            combinations.append({
                "environment": env_name,
                "company": company_name,
                "environment_description": env_config["description"],
                "base_url": env_config["base_url"],
                "cooorg_id": company_info["CoOrgId"],
                "nw_id": company_info["nwId"],
                "is_default": company_name == env_config["default_company"]
            })
    
    return combinations

def get_environment_info(env_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Get comprehensive environment information including all companies
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        
    Returns:
        Dictionary with comprehensive environment info
    """
    env_config = get_environment_config(env_name)
    env_name = env_name or DEFAULT_ENVIRONMENT
    
    return {
        "name": env_name,
        "description": env_config["description"],
        "auth_endpoint": env_config["auth_endpoint"],
        "base_url": env_config["base_url"],
        "default_company": env_config["default_company"],
        "companies": env_config["companies"],
        "available_companies": list(env_config["companies"].keys()),
        "lifecycle": env_config["lifecycle"],
        "tenant": env_config["tenant"]
    }

def validate_environment_company_combination(env_name, company):
    """
    Validate that a specific environment/company combination is valid
    
    Args:
        env_name: Environment name
        company: Company name
        
    Returns:
        tuple: (is_valid, error_message)
    """
    try:
        env_config = get_environment_config(env_name)
        available_companies = list(env_config["companies"].keys())
        
        if company not in available_companies:
            return False, f"Company '{company}' not available in environment '{env_name}'. Available: {available_companies}"
        
        return True, "Valid combination"
    except Exception as e:
        return False, str(e)

def get_api_config(env_name=None):
    """
    Get API configuration for authentication
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        
    Returns:
        Dictionary with API configuration
    """
    env_config = get_environment_config(env_name)
    return {
        "auth_endpoint": env_config["auth_endpoint"],
        "username": env_config["username"],
        "password": env_config["password"]
    }

def get_environment_variables(env_name=None):
    """
    Get environment variables for authentication request
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        
    Returns:
        Dictionary with environment variables
    """
    env_config = get_environment_config(env_name)
    return {
        "Lifecycle": env_config["lifecycle"],
        "Environment": env_config["environment"],
        "Tenant": env_config["tenant"]
    }

def get_base_url(env_name=None):
    """
    Get base URL for API endpoints
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        
    Returns:
        Base URL string
    """
    env_config = get_environment_config(env_name)
    return env_config["base_url"]

def get_cooorg_id(env_name=None, company=None):
    """
    Get CoOrgId for a specific company and environment
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        company: Company name (defaults to default_company for environment)
        
    Returns:
        CoOrgId string
    """
    env_config = get_environment_config(env_name)
    
    if company is None:
        company = env_config["default_company"]
    
    companies = env_config["companies"]
    if company not in companies:
        available_companies = list(companies.keys())
        raise ValueError(f"Company '{company}' not found in environment '{env_name or DEFAULT_ENVIRONMENT}'. Available companies: {available_companies}")
    
    return companies[company]["CoOrgId"]

def get_nw_id(env_name=None, company=None):
    """
    Get nwId for a specific company and environment
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        company: Company name (defaults to default_company for environment)
        
    Returns:
        nwId string
    """
    env_config = get_environment_config(env_name)
    
    if company is None:
        company = env_config["default_company"]
    
    companies = env_config["companies"]
    if company not in companies:
        available_companies = list(companies.keys())
        raise ValueError(f"Company '{company}' not found in environment '{env_name or DEFAULT_ENVIRONMENT}'. Available companies: {available_companies}")
    
    return companies[company]["nwId"]

def get_company_info(env_name=None, company=None):
    """
    Get complete company information (CoOrgId and nwId) for a specific company and environment
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        company: Company name (defaults to default_company for environment)
        
    Returns:
        Dictionary with CoOrgId and nwId
    """
    env_config = get_environment_config(env_name)
    
    if company is None:
        company = env_config["default_company"]
    
    companies = env_config["companies"]
    if company not in companies:
        available_companies = list(companies.keys())
        raise ValueError(f"Company '{company}' not found in environment '{env_name or DEFAULT_ENVIRONMENT}'. Available companies: {available_companies}")
    
    return companies[company]

def get_available_companies(env_name=None):
    """
    Get list of available companies for an environment
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        
    Returns:
        List of available company names
    """
    env_config = get_environment_config(env_name)
    return list(env_config["companies"].keys())

def get_environment_summary(env_name=None):
    """
    Get a comprehensive summary of environment configuration
    
    Args:
        env_name: Name of the environment (defaults to DEFAULT_ENVIRONMENT)
        
    Returns:
        Dictionary with complete environment info
    """
    env_config = get_environment_config(env_name)
    
    return {
        "environment": env_name or DEFAULT_ENVIRONMENT,
        "auth_endpoint": env_config["auth_endpoint"],
        "base_url": env_config["base_url"],
        "default_company": env_config["default_company"],
        "default_cooorg_id": env_config["companies"][env_config["default_company"]]["CoOrgId"],
        "default_nw_id": env_config["companies"][env_config["default_company"]]["nwId"],
        "available_companies": list(env_config["companies"].keys()),
        "all_company_info": env_config["companies"],
        "description": env_config["description"]
    }

def list_available_environments():
    """
    List all available environments with descriptions
    
    Returns:
        Dictionary with environment names and descriptions
    """
    return {name: config["description"] for name, config in ENVIRONMENTS.items()}

def switch_default_environment(env_name):
    """
    Switch the default environment
    
    Args:
        env_name: Name of the environment to set as default
    """
    global DEFAULT_ENVIRONMENT
    if env_name not in ENVIRONMENTS:
        raise ValueError(f"Environment '{env_name}' not found. Available environments: {list(ENVIRONMENTS.keys())}")
    
    DEFAULT_ENVIRONMENT = env_name
    print(f"Default environment switched to: {env_name}")

# =============================================================================
# BACKWARD COMPATIBILITY & INITIALIZATION
# =============================================================================
# These maintain backward compatibility with existing code

# Backward compatibility - these will use the default environment
API_CONFIG = get_api_config()
ENVIRONMENT_CONFIG = get_environment_variables()

# Print static configuration info on import (only if not in quiet mode)
import os
if os.getenv('COX_API_QUIET_MODE', 'false').lower() != 'true':
    print("📋 Static Configuration Loaded:")
    print(f"   Default fallback environment: {DEFAULT_ENVIRONMENT}")
    print(f"   Available environments: {list(ENVIRONMENTS.keys())}")
    print(f"   Fallback environment description: {ENVIRONMENTS[DEFAULT_ENVIRONMENT]['description']}")
    print("   💡 Active environment is controlled by CurrentConfiguration.py")
