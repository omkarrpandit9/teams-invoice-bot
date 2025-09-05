#!/usr/bin/env python3
"""
Local Configuration Template
============================

This file serves as a template for creating your personal local configuration.
Copy this file to one of these names (gitignored):
- local_config.py
- user_config.py

🔐 SECURITY NOTICE:
This file will contain your credentials. Never commit it to git.
The .gitignore file is configured to exclude these patterns.

Setup Instructions:
1. Copy this file to 'local_config.py' in the same directory
2. Update the CREDENTIALS dictionary with your actual credentials
3. Optionally customize the DEFAULT_PROFILE if desired

Alternative: Use Environment Variables
=====================================
Instead of this file, you can set environment variables:
- COX_API_USERNAME=your_username
- COX_API_PASSWORD=your_password
- COX_API_ENV=E2ENext
- COX_API_COMPANY=Nissan
- COX_API_PROFILE=integration
"""

# =============================================================================
# CREDENTIALS (REQUIRED)
# =============================================================================
# Your Cox Vehicle API credentials
CREDENTIALS = {
    'username': 'your_username_here',
    'password': 'your_password_here'
}

# Alternative individual constants (for backwards compatibility)
USERNAME = 'your_username_here'
PASSWORD = 'your_password_here'

# =============================================================================
# DEFAULT CONFIGURATION PREFERENCES (OPTIONAL)
# =============================================================================
# Set your preferred default environment and company
# These will override the system defaults

DEFAULT_PROFILE = "integration"  # development, integration, production

# Or set individual preferences
PREFERRED_ENVIRONMENT = "E2ENext"
PREFERRED_COMPANY = "Nissan"
PREFERRED_INVENTORY_TYPE = "NEW"

# =============================================================================
# DEVELOPMENT SETTINGS (OPTIONAL)
# =============================================================================
# Additional settings for development convenience

DEVELOPMENT_SETTINGS = {
    "debug_mode": True,
    "verbose_logging": True,
    "auto_generate_stock_numbers": True,
    "default_vin_prefix": "1HGBH41JXMN",  # Honda Civic prefix for testing
}
