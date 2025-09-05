#!/usr/bin/env python3
"""
Teams Copilot Invoice Trigger - Enhanced Multi-User Support
==========================================================

Enhanced version with user identity mapping for:
- Teams ID: Omkar.Pandit@coxautoinc.com
- Cox System ID: omkar.pandit@coxmgmt-nonprod.com
"""

import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

# Add the parent directory to path to import our invoice creator
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))

from InvoiceCreation.modular_invoice_creator import InvoiceCreator

def load_user_mappings():
    """Load user mapping configuration from JSON file"""
    try:
        mapping_file = Path(__file__).parent / "user_mapping.json"
        if mapping_file.exists():
            with open(mapping_file, 'r') as f:
                return json.load(f)
        else:
            print(f"⚠️ User mapping file not found: {mapping_file}")
            return {"user_mappings": {}, "settings": {}}
    except Exception as e:
        print(f"❌ Error loading user mappings: {e}")
        return {"user_mappings": {}, "settings": {}}

def validate_and_map_user(teams_user_id):
    """
    Validate Teams user and map to Cox system credentials
    
    Args:
        teams_user_id: Teams user ID (e.g., Omkar.Pandit@coxautoinc.com)
    
    Returns:
        tuple: (is_authorized, user_config, error_message)
    """
    user_mappings = load_user_mappings()
    mappings = user_mappings.get("user_mappings", {})
    
    # Check if user exists in mapping
    if teams_user_id not in mappings:
        return False, None, f"Teams user {teams_user_id} not found in authorized users list"
    
    user_config = mappings[teams_user_id]
    cox_user_id = user_config.get("cox_user_id")
    
    if not cox_user_id:
        return False, None, f"No Cox system mapping found for {teams_user_id}"
    
    # Validate permissions
    permissions = user_config.get("permissions", [])
    if "create_invoice" not in permissions:
        return False, None, f"User {teams_user_id} does not have invoice creation permissions"
    
    return True, user_config, None

def create_invoice_from_teams_enhanced(sale_price=None, customer_id=None, vehicle_vin=None, 
                                     taxes=None, fees=None, trade_in=None, teams_user_id=None):
    """
    Create invoice with enhanced user mapping support
    
    Args:
        sale_price: Sale price in USD
        customer_id: Specific customer ID (optional)  
        vehicle_vin: Specific vehicle VIN (optional)
        taxes: Tax amount (default: 2750.00)
        fees: Dealer fees (default: 595.00)
        trade_in: Trade-in value (default: 5000.00)
        teams_user_id: Teams user ID (e.g., Omkar.Pandit@coxautoinc.com)
    
    Returns:
        dict: Invoice creation result with user mapping information
    """
    try:
        # Validate user authorization and get Cox system mapping
        if teams_user_id:
            is_authorized, user_config, error_msg = validate_and_map_user(teams_user_id)
            if not is_authorized:
                print(f"❌ Authorization failed: {error_msg}")
                return {
                    "success": False,
                    "error": error_msg,
                    "teams_user": teams_user_id,
                    "message": f"❌ Authorization failed for {teams_user_id}"
                }
            
            # Extract user information
            cox_user_id = user_config["cox_user_id"]
            display_name = user_config["display_name"] 
            permissions = user_config.get("permissions", [])
            default_environment = user_config.get("default_environment", "E2ENext")
            
            print(f"🔐 User Identity Mapping:")
            print(f"   Teams User: {teams_user_id}")
            print(f"   Display Name: {display_name}")
            print(f"   Cox System User: {cox_user_id}")
            print(f"   Permissions: {', '.join(permissions)}")
            print(f"   Environment: {default_environment}")
            
        else:
            # Fallback for testing without user ID
            cox_user_id = "system-default"
            display_name = "System Default"
            teams_user_id = "system"
            print(f"🔐 Using system default authentication")
        
        # Set defaults with validation
        sale_price = float(sale_price) if sale_price else 32000.00
        taxes = float(taxes) if taxes else 2750.00
        fees = float(fees) if fees else 595.00
        trade_in = float(trade_in) if trade_in else 5000.00
        
        # Apply user-specific limits if configured
        user_mappings = load_user_mappings()
        max_sale_price = user_mappings.get("settings", {}).get("max_sale_price", 100000)
        if sale_price > max_sale_price:
            error_msg = f"Sale price ${sale_price:,.2f} exceeds maximum allowed ${max_sale_price:,.2f}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "error": error_msg,
                "teams_user": teams_user_id,
                "cox_user": cox_user_id if 'cox_user_id' in locals() else None,
                "message": f"❌ Sale price limit exceeded"
            }
        
        print(f"🚀 Teams Copilot Enhanced Invoice Creation:")
        print(f"   Teams User: {teams_user_id}")
        print(f"   Cox User: {cox_user_id}")
        print(f"   Sale Price: ${sale_price:,.2f}")
        print(f"   Taxes: ${taxes:,.2f}")
        print(f"   Fees: ${fees:,.2f}")
        print(f"   Trade-in: ${trade_in:,.2f}")
        
        # Initialize the invoice creator
        creator = InvoiceCreator()
        
        # Create invoice with enhanced context
        invoice = creator.create_invoice(
            customer_id=int(customer_id) if customer_id else None,
            vehicle_vin=vehicle_vin,
            sale_amount=sale_price,
            taxes=taxes,
            dealer_fees=fees,
            trade_in_value=trade_in,
            payment_method="Teams Copilot (Multi-User)",
            special_instructions=f"Invoice created by {display_name} ({teams_user_id}) via Teams Copilot - Cox System User: {cox_user_id}"
        )
        
        # Display the invoice
        creator.display_invoice(invoice)
        
        # Create audit log entry
        audit_log = {
            "timestamp": datetime.now().isoformat(),
            "teams_user_id": teams_user_id,
            "cox_user_id": cox_user_id,
            "display_name": display_name,
            "invoice_number": invoice["invoice_metadata"]["invoice_number"],
            "sale_price": sale_price,
            "total_amount": invoice["pricing"]["total_amount"],
            "customer_name": invoice["customer_details"]["customer_name"],
            "vehicle_vin": invoice["vehicle_details"]["vin"],
            "action": "create_invoice_via_teams",
            "success": True
        }
        
        print(f"\n📝 Audit Trail:")
        print(f"   Timestamp: {audit_log['timestamp']}")
        print(f"   Teams User: {audit_log['teams_user_id']}")
        print(f"   Cox User: {audit_log['cox_user_id']}")
        print(f"   Invoice: {audit_log['invoice_number']}")
        print(f"   Total: ${audit_log['total_amount']:,.2f}")
        
        # Return enhanced success result for Teams
        return {
            "success": True,
            "invoice_number": invoice["invoice_metadata"]["invoice_number"],
            "total_amount": invoice["pricing"]["total_amount"],
            "customer_name": invoice["customer_details"]["customer_name"],
            "vehicle_info": f"{invoice['vehicle_details']['year']} {invoice['vehicle_details']['make']} {invoice['vehicle_details']['model']}",
            "teams_user": teams_user_id,
            "cox_user": cox_user_id,
            "display_name": display_name,
            "audit_log": audit_log,
            "message": f"✅ Invoice {invoice['invoice_metadata']['invoice_number']} created successfully by {display_name}!"
        }
        
    except Exception as e:
        error_msg = f"❌ Error creating invoice: {str(e)}"
        print(error_msg)
        
        # Create error audit log
        error_audit = {
            "timestamp": datetime.now().isoformat(),
            "teams_user_id": teams_user_id,
            "cox_user_id": cox_user_id if 'cox_user_id' in locals() else None,
            "action": "create_invoice_via_teams",
            "success": False,
            "error": str(e)
        }
        
        return {
            "success": False,
            "error": str(e),
            "teams_user": teams_user_id,
            "cox_user": cox_user_id if 'cox_user_id' in locals() else None,
            "audit_log": error_audit,
            "message": error_msg
        }

def main():
    """Enhanced main function with user mapping support"""
    parser = argparse.ArgumentParser(description='Create invoice from Teams Copilot with user mapping')
    parser.add_argument('--sale-price', type=float, help='Sale price in USD')
    parser.add_argument('--customer-id', type=int, help='Customer ID')
    parser.add_argument('--vehicle-vin', help='Vehicle VIN')
    parser.add_argument('--taxes', type=float, help='Tax amount')
    parser.add_argument('--fees', type=float, help='Dealer fees')
    parser.add_argument('--trade-in', type=float, help='Trade-in value')
    parser.add_argument('--teams-user', help='Teams user ID (e.g., Omkar.Pandit@coxautoinc.com)')
    parser.add_argument('--json-output', action='store_true', help='Output result as JSON')
    
    args = parser.parse_args()
    
    # Create invoice with enhanced user mapping
    result = create_invoice_from_teams_enhanced(
        sale_price=args.sale_price,
        customer_id=args.customer_id,
        vehicle_vin=args.vehicle_vin,
        taxes=args.taxes,
        fees=args.fees,
        trade_in=args.trade_in,
        teams_user_id=args.teams_user
    )
    
    # Output result
    if args.json_output:
        print(json.dumps(result, indent=2))
    
    return 0 if result["success"] else 1

if __name__ == "__main__":
    exit(main())
