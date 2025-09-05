#!/usr/bin/env python3
"""
Current Configuration Module
============================

This module contains the CURRENT ACTIVE configuration settings for the Cox Vehicle API.
This is the SINGLE POINT OF CONTROL for switching environments and companies per run/session.
Think of this as your active Postman environment selector - change these values to switch contexts.

The static configuration (all available environments/companies) is stored in config.py
This file controls WHICH of those configurations is currently active.

Enhanced Features:
- Environment variable overrides for runtime configuration
- Configuration profiles for common scenarios
- Enhanced validation and logging
- No hardcoded personal information

🔐 SECURITY NOTICE:
This file contains no credentials. All sensitive information is loaded from environment variables.

Environment Variables:
- COX_API_ENV: Override environment (e.g., 'E2ENext', 'RPDevPartner')
- COX_API_COMPANY: Override company (e.g., 'Nissan', 'Chevrolet', 'Ford')
- COX_API_INVENTORY_TYPE: Override inventory type (e.g., 'NEW', 'USED')
- COX_API_PROFILE: Use a predefined profile (e.g., 'development', 'integration')
"""

import os
import logging
from datetime import datetime
from typing import Dict, Any, Optional, Tuple
from .config import (
    get_environment_config, 
    get_environment_companies, 
    get_all_environments,
    validate_environment_company,
    get_all_valid_combinations,
    DEFAULT_ENVIRONMENT
)

# Configure logging for this module
config_logger = logging.getLogger('CurrentConfiguration')

# Set logging level based on quiet mode
if os.getenv('COX_API_QUIET_MODE', 'false').lower() == 'true':
    config_logger.setLevel(logging.ERROR)  # Only show errors in quiet mode
else:
    config_logger.setLevel(logging.INFO)   # Normal logging

# =============================================================================
# CONFIGURATION PROFILES - PRESET CONFIGURATIONS FOR COMMON SCENARIOS
# =============================================================================

CONFIGURATION_PROFILES = {
    "development": {
        "environment": "RPDevPartner",
        "company": "Chevrolet",
        "inventory_type": "NEW",
        "description": "Development environment with Chevrolet company for initial development and testing"
    },
    "integration": {
        "environment": "E2ENext", 
        "company": "Nissan",
        "inventory_type": "NEW",
        "description": "Integration testing environment with Nissan company for end-to-end testing"
    },
    "testpartner": {
        "environment": "TestPartner",
        "company": "Chevrolet",
        "inventory_type": "NEW",
        "description": "Test Partner environment for pre-production patch verification with Chevrolet company"
    },
    "production": {
        "environment": "Production",
        "company": "Nissan", 
        "inventory_type": "NEW",
        "description": "Production environment with Nissan company for live operations"
    },
    "dev_nissan": {
        "environment": "RPDevPartner",
        "company": "Nissan",
        "inventory_type": "NEW", 
        "description": "Development environment with Nissan company for Nissan-specific development"
    },
    "dev_ford": {
        "environment": "RPDevPartner",
        "company": "Ford",
        "inventory_type": "NEW",
        "description": "Development environment with Ford company for Ford-specific development"
    }
}

# =============================================================================
# BASE CONFIGURATION - DEFAULT VALUES (THESE SERVE AS FALLBACKS)
# =============================================================================
# These values are used as defaults when no environment variables or profiles are set
# Change these to your preferred default environment for development

_BASE_ENVIRONMENT = "E2ENext"  # Updated to use E2ENext as default
_BASE_COMPANY = None  # Will use the environment's default company
_BASE_INVENTORY_TYPE = "NEW"

# Current Active Configuration (Priority: Profile > Env Vars > Base Config)
CURRENT_ENVIRONMENT = os.getenv('COX_API_ENV', _BASE_ENVIRONMENT)

# Determine company - use environment default if not specified
if _BASE_COMPANY is None:
    try:
        env_config = get_environment_config(CURRENT_ENVIRONMENT)
        _BASE_COMPANY = env_config["default_company"]
    except:
        _BASE_COMPANY = "Chevrolet"  # Ultimate fallback

CURRENT_COMPANY = os.getenv('COX_API_COMPANY', _BASE_COMPANY)

CURRENT_INVENTORY_TYPE = os.getenv('COX_API_INVENTORY_TYPE', _BASE_INVENTORY_TYPE)

# Check for profile override via COX_API_PROFILE environment variable
_PROFILE_NAME = os.getenv('COX_API_PROFILE')
if _PROFILE_NAME and _PROFILE_NAME in CONFIGURATION_PROFILES:
    profile = CONFIGURATION_PROFILES[_PROFILE_NAME]
    CURRENT_ENVIRONMENT = profile["environment"]
    CURRENT_COMPANY = profile["company"]  
    CURRENT_INVENTORY_TYPE = profile["inventory_type"]
    config_logger.info(f"Using configuration profile '{_PROFILE_NAME}': {profile['description']}")

# Current Active Settings for Development/Testing
CURRENT_TEST_SETTINGS = {
    "environment": CURRENT_ENVIRONMENT,
    "company": CURRENT_COMPANY,
    "inventory_type": CURRENT_INVENTORY_TYPE,
    "verbose_logging": True,
    "auto_generate_stock_numbers": True,
    "debug_mode": os.getenv('COX_API_DEBUG', 'false').lower() == 'true',
    "profile_used": _PROFILE_NAME,
    "config_timestamp": datetime.now().isoformat()
}

# =============================================================================
# ENHANCED CONFIGURATION ACCESS FUNCTIONS
# =============================================================================

def get_current_environment():
    """
    Get the current active environment
    
    Returns:
        str: Current environment name
    """
    return CURRENT_ENVIRONMENT

def get_current_company():
    """
    Get the current active company
    
    Returns:
        str: Current company name
    """
    return CURRENT_COMPANY

def get_current_inventory_type():
    """
    Get the current active inventory type
    
    Returns:
        str: Current inventory type
    """
    return CURRENT_INVENTORY_TYPE

def get_current_profile():
    """
    Get the current active profile name if any
    
    Returns:
        str: Current profile name or None if no profile is active
    """
    return _PROFILE_NAME

def get_current_settings():
    """
    Get all current active settings
    
    Returns:
        dict: Dictionary with all current settings
    """
    return CURRENT_TEST_SETTINGS.copy()

def get_defaults():
    """
    Get default parameters for vehicle operations using current configuration
    
    Returns:
        dict: Dictionary with default parameters
    """
    return {
        "environment": CURRENT_ENVIRONMENT,
        "company": CURRENT_COMPANY,
        "inventory_type": CURRENT_INVENTORY_TYPE
    }

def get_configuration_source():
    """
    Get information about how the current configuration was determined
    
    Returns:
        dict: Configuration source information
    """
    sources = []
    
    if _PROFILE_NAME:
        sources.append(f"Profile: {_PROFILE_NAME}")
    
    env_overrides = []
    if os.getenv('COX_API_ENV'):
        env_overrides.append("COX_API_ENV")
    if os.getenv('COX_API_COMPANY'):
        env_overrides.append("COX_API_COMPANY")
    if os.getenv('COX_API_INVENTORY_TYPE'):
        env_overrides.append("COX_API_INVENTORY_TYPE")
    
    if env_overrides:
        sources.append(f"Environment variables: {', '.join(env_overrides)}")
    
    if not sources:
        sources.append("Base configuration (hardcoded defaults)")
    
    return {
        "sources": sources,
        "profile": _PROFILE_NAME,
        "environment_overrides": env_overrides,
        "base_environment": _BASE_ENVIRONMENT,
        "base_company": _BASE_COMPANY,
        "active_environment": CURRENT_ENVIRONMENT,
        "active_company": CURRENT_COMPANY
    }

# =============================================================================
# CONFIGURATION PROFILE MANAGEMENT
# =============================================================================

def list_available_profiles():
    """
    List all available configuration profiles
    
    Returns:
        dict: Available profiles with descriptions
    """
    return {name: profile["description"] for name, profile in CONFIGURATION_PROFILES.items()}

def get_profile_details(profile_name):
    """
    Get detailed information about a specific profile
    
    Args:
        profile_name: Name of the profile
        
    Returns:
        dict: Profile configuration details or None if not found
    """
    return CONFIGURATION_PROFILES.get(profile_name)

def apply_profile(profile_name):
    """
    Apply a configuration profile (runtime override - does not persist)
    
    Args:
        profile_name: Name of the profile to apply
        
    Returns:
        tuple: (success, message)
    """
    if profile_name not in CONFIGURATION_PROFILES:
        available = list(CONFIGURATION_PROFILES.keys())
        return False, f"Profile '{profile_name}' not found. Available profiles: {available}"
    
    profile = CONFIGURATION_PROFILES[profile_name]
    
    # Note: This would require global variable modification which is not recommended
    # Instead, this function documents how to apply profiles
    message = f"""
To apply profile '{profile_name}', set this environment variable:
export COX_API_PROFILE={profile_name}

Or set individual variables:
export COX_API_ENV={profile['environment']}
export COX_API_COMPANY={profile['company']}
export COX_API_INVENTORY_TYPE={profile['inventory_type']}

Then restart your application.
    """
    
    return True, message.strip()

def show_profile_guide():
    """
    Show a guide for using configuration profiles
    """
    print("\n" + "=" * 80)
    print("CONFIGURATION PROFILE GUIDE")
    print("=" * 80)
    print("Available profiles:")
    print("")
    
    for name, profile in CONFIGURATION_PROFILES.items():
        current_marker = "👉 CURRENT" if name == _PROFILE_NAME else "  "
        print(f"{current_marker} {name}:")
        print(f"    Environment: {profile['environment']}")
        print(f"    Company: {profile['company']}")
        print(f"    Inventory Type: {profile['inventory_type']}")
        print(f"    Description: {profile['description']}")
        print("")
    
    print("To use a profile, set the COX_API_PROFILE environment variable:")
    print("export COX_API_PROFILE=development")
    print("export COX_API_PROFILE=integration")
    print("export COX_API_PROFILE=production")
    print("")
    print("Or set individual environment variables:")
    print("export COX_API_ENV=E2ENext")
    print("export COX_API_COMPANY=Nissan")
    print("export COX_API_INVENTORY_TYPE=NEW")
    print("=" * 80)

# =============================================================================
# ENHANCED CONFIGURATION VALIDATION & INFO
# =============================================================================

def validate_current_configuration():
    """
    Validate that the current configuration is valid
    
    Returns:
        tuple: (is_valid, error_message)
    """
    try:
        # Check if environment exists
        env_config = get_environment_config(CURRENT_ENVIRONMENT)
        
        # Check if company exists in the environment
        available_companies = list(get_environment_companies(CURRENT_ENVIRONMENT).keys())
        if CURRENT_COMPANY not in available_companies:
            return False, f"Company '{CURRENT_COMPANY}' not available in environment '{CURRENT_ENVIRONMENT}'. Available: {available_companies}"
        
        return True, "Configuration is valid"
    except Exception as e:
        return False, str(e)

def get_current_environment_info():
    """
    Get detailed information about the current environment configuration
    
    Returns:
        dict: Detailed environment information
    """
    try:
        env_config = get_environment_config(CURRENT_ENVIRONMENT)
        config_source = get_configuration_source()
        
        return {
            "environment": CURRENT_ENVIRONMENT,
            "company": CURRENT_COMPANY,
            "inventory_type": CURRENT_INVENTORY_TYPE,
            "base_url": env_config["base_url"],
            "auth_endpoint": env_config["auth_endpoint"],
            "description": env_config["description"],
            "available_companies": list(get_environment_companies(CURRENT_ENVIRONMENT).keys()),
            "company_info": env_config["companies"][CURRENT_COMPANY],
            "is_valid": validate_current_configuration()[0],
            "configuration_source": config_source,
            "profile_used": _PROFILE_NAME,
            "environment_overrides": config_source["environment_overrides"]
        }
    except Exception as e:
        return {
            "environment": CURRENT_ENVIRONMENT,
            "company": CURRENT_COMPANY,
            "error": str(e),
            "is_valid": False,
            "configuration_source": get_configuration_source()
        }

def print_current_configuration():
    """
    Print the current active configuration with validation and source information
    """
    # Check for quiet mode
    if os.getenv('COX_API_QUIET_MODE', 'false').lower() == 'true':
        return
        
    print("=" * 80)
    print("CURRENT ACTIVE CONFIGURATION")
    print("=" * 80)
    
    info = get_current_environment_info()
    
    if info.get("is_valid", False):
        print(f"✅ Environment: {info['environment']}")
        print(f"✅ Company: {info['company']}")
        print(f"✅ Inventory Type: {info['inventory_type']}")
        print(f"   Base URL: {info['base_url']}")
        print(f"   Description: {info['description']}")
        print(f"   Available Companies: {', '.join(info['available_companies'])}")
        print(f"   Company CoOrgId: {info['company_info']['CoOrgId']}")
        print(f"   Company nwId: {info['company_info']['nwId']}")
        
        # Show configuration source
        if info.get('profile_used'):
            print(f"   📋 Profile: {info['profile_used']}")
        if info.get('environment_overrides'):
            print(f"   🔧 Environment Variables: {', '.join(info['environment_overrides'])}")
        if not info.get('profile_used') and not info.get('environment_overrides'):
            print(f"   📝 Source: Base configuration (hardcoded defaults)")
            
    else:
        print(f"❌ Environment: {info['environment']}")
        print(f"❌ Company: {info['company']}")
        print(f"❌ Error: {info.get('error', 'Unknown error')}")
        print(f"   Configuration Source: {info.get('configuration_source', 'Unknown')}")
    
    print("=" * 80)
    print("Configuration Options:")
    print("  • Edit base values in CurrentConfiguration.py")
    print("  • Use environment variables: COX_API_ENV, COX_API_COMPANY, COX_API_INVENTORY_TYPE")
    print("  • Use configuration profiles: COX_API_PROFILE=development|integration|production")
    print("=" * 80)

# =============================================================================
# ENHANCED ENVIRONMENT SWITCHING UTILITIES
# =============================================================================

def list_available_environments_with_companies():
    """
    List all available environments with their companies
    
    Returns:
        dict: Environment info with companies
    """
    environments = get_all_environments()
    detailed_info = {}
    
    for env_name, description in environments.items():
        try:
            companies = list(get_environment_companies(env_name).keys())
            detailed_info[env_name] = {
                "description": description,
                "companies": companies
            }
        except Exception as e:
            detailed_info[env_name] = {
                "description": description,
                "error": str(e)
            }
    
    return detailed_info

def show_environment_switching_guide():
    """
    Show a comprehensive guide for switching environments
    """
    print("\n" + "=" * 100)
    print("ENVIRONMENT SWITCHING GUIDE")
    print("=" * 100)
    print("Multiple ways to configure your environment:")
    print("")
    
    print("1. CONFIGURATION PROFILES (Recommended)")
    print("-" * 40)
    print("Set COX_API_PROFILE environment variable to use preset configurations:")
    for name, profile in CONFIGURATION_PROFILES.items():
        current_marker = "👉 CURRENT" if name == _PROFILE_NAME else "  "
        print(f"{current_marker} export COX_API_PROFILE={name}")
        print(f"    → {profile['environment']} environment, {profile['company']} company")
        print(f"    → {profile['description']}")
    print("")
    
    print("2. INDIVIDUAL ENVIRONMENT VARIABLES")
    print("-" * 40)
    print("Set specific variables for custom configurations:")
    print("export COX_API_ENV=E2ENext         # Environment")
    print("export COX_API_COMPANY=Nissan      # Company") 
    print("export COX_API_INVENTORY_TYPE=NEW  # Inventory Type")
    print("export COX_API_DEBUG=true          # Enable debug mode")
    print("")
    
    print("3. BASE CONFIGURATION (Code Changes)")
    print("-" * 40)
    print("Edit _BASE_ENVIRONMENT and _BASE_COMPANY in CurrentConfiguration.py")
    print("")
    
    print("Available Environments and Companies:")
    print("-" * 40)
    
    env_info = list_available_environments_with_companies()
    for env_name, info in env_info.items():
        current_marker = "🔹 CURRENT" if env_name == CURRENT_ENVIRONMENT else "  "
        print(f"{current_marker} {env_name}: {info['description']}")
        if 'companies' in info:
            for company in info['companies']:
                company_marker = "    👉 CURRENT" if company == CURRENT_COMPANY and env_name == CURRENT_ENVIRONMENT else "    -"
                print(f"{company_marker} {company}")
        print("")
    
    print("=" * 100)

def show_configuration_status():
    """
    Show comprehensive configuration status and options
    """
    print("\n" + "=" * 100)
    print("CONFIGURATION STATUS & OPTIONS")
    print("=" * 100)
    
    # Current configuration
    print_current_configuration()
    print("")
    
    # Available profiles
    print("AVAILABLE CONFIGURATION PROFILES:")
    print("-" * 50)
    for name, profile in CONFIGURATION_PROFILES.items():
        current_marker = "👉 ACTIVE" if name == _PROFILE_NAME else "  "
        print(f"{current_marker} {name}:")
        print(f"    Environment: {profile['environment']}")
        print(f"    Company: {profile['company']}")
        print(f"    Description: {profile['description']}")
        print("")
    
    # Configuration source details
    source_info = get_configuration_source()
    print("CONFIGURATION SOURCE:")
    print("-" * 50)
    for source in source_info["sources"]:
        print(f"✓ {source}")
    print("")
    
    print("=" * 100)

# =============================================================================
# ENHANCED INITIALIZATION & VALIDATION
# =============================================================================

# Log configuration initialization
config_logger.info("Initializing Cox Vehicle API Configuration")

# Validate configuration on import
_is_valid, _error_message = validate_current_configuration()
if not _is_valid:
    config_logger.warning(f"Current configuration is invalid: {_error_message}")
    print(f"⚠️  WARNING: Current configuration is invalid: {_error_message}")
    print("Please check your configuration settings")
else:
    # Log successful configuration
    source_info = get_configuration_source()
    config_source_summary = ", ".join(source_info["sources"])
    config_logger.info(f"Configuration loaded: {CURRENT_ENVIRONMENT}/{CURRENT_COMPANY} (Source: {config_source_summary})")
    
    # Print user-friendly status (only if not in quiet mode)
    if os.getenv('COX_API_QUIET_MODE', 'false').lower() != 'true':
        if _PROFILE_NAME:
            print(f"✅ Configuration profile '{_PROFILE_NAME}': {CURRENT_ENVIRONMENT} environment, {CURRENT_COMPANY} company")
        else:
            print(f"✅ Current configuration: {CURRENT_ENVIRONMENT} environment, {CURRENT_COMPANY} company")
        
        # Show any environment variable overrides
        env_overrides = source_info["environment_overrides"]
        if env_overrides:
            print(f"🔧 Environment variable overrides: {', '.join(env_overrides)}")

# Export configuration summary for other modules
CONFIGURATION_SUMMARY = {
    "environment": CURRENT_ENVIRONMENT,
    "company": CURRENT_COMPANY,
    "inventory_type": CURRENT_INVENTORY_TYPE,
    "profile": _PROFILE_NAME,
    "is_valid": _is_valid,
    "source": get_configuration_source(),
    "timestamp": datetime.now().isoformat()
}
