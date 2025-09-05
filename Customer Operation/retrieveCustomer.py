#!/usr/bin/env python3
"""
Retrieve Customer (Vendor) Example
Usage:
    python retrieveCustomer.py <vendor_name> [company_id]
"""
import sys
from customer_business_logic import VendorBusinessLogic
from customer_request_builder import NextWorldVendorRequestBuilder
import os
import pathlib
# Add workspace root and AuthAndEnvironments to sys.path
workspace_root = pathlib.Path(__file__).resolve().parents[1]
auth_env_path = workspace_root / "AuthAndEnvironments"
sys.path.insert(0, str(auth_env_path))
sys.path.insert(0, str(workspace_root))
from AuthAndEnvironments.AuthAndEnvironment import authenticate_api_for_environment, get_api_configuration

def main():
    # Default values for demonstration
    vendor_name = "ExampleVendor"
    environment = None  # Use default environment

    # Authenticate and get API config
    access_token = authenticate_api_for_environment(environment)
    if not access_token:
        print("Authentication failed. Cannot proceed.")
        return
    config = get_api_configuration(environment)
    base_url = config["base_url"]

    # Build vendor filter (no company)
    # Build customer filter (ContactRoleGrouping: CUST with additional contact info and functions)
    filter_struct = {
        "$and": [
            {"ContactType": "Organization"},
            {"ContactRoleGrouping": {"$multi": ["CUST"]}},
            {"$ex_Name:NameName": {"$notempty": True}},
            {"Company": {"$notempty": True}},
            {"$ex_znwWorkflowInstance:WorkflowCurrentState": {"$in": ["ACTIVESTATE"]}},
            {"PrimaryEmail": {"$notempty": True}},
            {"PrimaryPhone": {"$notempty": True}},
            {"$ex_PrimaryAddress:AddressFull": {"$notempty": True}},
            {"CustomerFunction": {"$multi": ["BILLTO", "SHIPTO", "SOLDTO"]}}
        ]
    }

    # Build request and make API call
    request_builder = NextWorldVendorRequestBuilder()
    request = request_builder.build_vendor_fetch_request(
        base_url=base_url,
        access_token=access_token,
        filters=filter_struct,
        limit=1
    )

    # Debug: Print the configuration being used
    print(f"Using base URL: {base_url}")
    print(f"Using CoOrg ID: {config['cooorg_id']}")
    print(f"Using environment: {config['environment']}")

    # Make the API call
    import requests
    api_url = f"{base_url}/{request_builder.api_endpoint}"
    print(f"Making API call to: {api_url}")
    
    response = requests.post(
        url=api_url,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "CoOrgId": config["cooorg_id"]
        },
        json=request["payload"],
        timeout=30
    )
    print(f"Status Code: {response.status_code}")
    try:
        print("Response:", response.json())
    except Exception:
        print("Raw Response:", response.text)

if __name__ == "__main__":
    main()
