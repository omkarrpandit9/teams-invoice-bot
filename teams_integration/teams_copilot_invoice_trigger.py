#!/usr/bin/env python3
"""
Teams Copilot Invoice Trigger
============================

This script can be called from Microsoft Teams Copilot via Power Automate
to trigger customer invoice creation with custom parameters.
"""

import sys
import json
import argparse
from pathlib import Path

# Add the parent directory to path to import our invoice creator
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))

from InvoiceCreation.modular_invoice_creator import InvoiceCreator

def create_invoice_from_teams(sale_price=None, customer_id=None, vehicle_vin=None, 
                             taxes=None, fees=None, trade_in=None, teams_user_id=None,
                             teams_user_name=None):
    """
    Create invoice with parameters from Teams Copilot
    
    Args:
        sale_price: Sale price in USD
        customer_id: Specific customer ID (optional)
        vehicle_vin: Specific vehicle VIN (optional)
        taxes: Tax amount (default: 2750.00)
        fees: Dealer fees (default: 595.00)
        trade_in: Trade-in value (default: 5000.00)
        teams_user_id: Teams user ID who triggered the request
        teams_user_name: Teams user display name
    
    Returns:
        dict: Invoice creation result
    """
    try:
        # Set defaults
        sale_price = float(sale_price) if sale_price else 30000.00
        taxes = float(taxes) if taxes else 2750.00
        fees = float(fees) if fees else 595.00
        trade_in = float(trade_in) if trade_in else 5000.00
        
        print(f"🚀 Teams Copilot triggered invoice creation:")
        print(f"   Requested by: {teams_user_name or 'Unknown'} ({teams_user_id or 'No ID'})")
        print(f"   Sale Price: ${sale_price:,.2f}")
        print(f"   Taxes: ${taxes:,.2f}")
        print(f"   Fees: ${fees:,.2f}")
        print(f"   Trade-in: ${trade_in:,.2f}")
        
        # Initialize the invoice creator
        creator = InvoiceCreator()
        
        # Create invoice
        invoice = creator.create_invoice(
            customer_id=int(customer_id) if customer_id else None,
            vehicle_vin=vehicle_vin,
            sale_amount=sale_price,
            taxes=taxes,
            dealer_fees=fees,
            trade_in_value=trade_in,
            payment_method=f"Teams Copilot - User: {teams_user_name or teams_user_id or 'Unknown'}",
            special_instructions=f"Invoice created via Teams Copilot by {teams_user_name or teams_user_id or 'Unknown User'} - Sale Price ${sale_price:,.2f}"
        )
        
        # Display the invoice
        creator.display_invoice(invoice)
        
        # Return success result for Teams
        return {
            "success": True,
            "invoice_number": invoice["invoice_metadata"]["invoice_number"],
            "total_amount": invoice["pricing"]["total_amount"],
            "customer_name": invoice["customer_details"]["customer_name"],
            "vehicle_info": f"{invoice['vehicle_details']['year']} {invoice['vehicle_details']['make']} {invoice['vehicle_details']['model']}",
            "requested_by": teams_user_name or teams_user_id or "Unknown User",
            "teams_user_id": teams_user_id,
            "message": f"✅ Invoice {invoice['invoice_metadata']['invoice_number']} created successfully by {teams_user_name or 'Unknown User'}!"
        }
        
    except Exception as e:
        error_msg = f"❌ Error creating invoice: {str(e)}"
        print(error_msg)
        return {
            "success": False,
            "error": str(e),
            "message": error_msg
        }

def main():
    """Main function for command line or Teams integration"""
    parser = argparse.ArgumentParser(description='Create invoice from Teams Copilot')
    parser.add_argument('--sale-price', type=float, help='Sale price in USD')
    parser.add_argument('--customer-id', type=int, help='Customer ID')
    parser.add_argument('--vehicle-vin', help='Vehicle VIN')
    parser.add_argument('--taxes', type=float, help='Tax amount')
    parser.add_argument('--fees', type=float, help='Dealer fees')
    parser.add_argument('--trade-in', type=float, help='Trade-in value')
    parser.add_argument('--teams-user-id', help='Teams user ID who triggered the request')
    parser.add_argument('--teams-user-name', help='Teams user display name')
    parser.add_argument('--json-output', action='store_true', help='Output result as JSON')
    
    args = parser.parse_args()
    
    # Create invoice
    result = create_invoice_from_teams(
        sale_price=args.sale_price,
        customer_id=args.customer_id,
        vehicle_vin=args.vehicle_vin,
        taxes=args.taxes,
        fees=args.fees,
        trade_in=args.trade_in,
        teams_user_id=args.teams_user_id,
        teams_user_name=args.teams_user_name
    )
    
    # Output result
    if args.json_output:
        print(json.dumps(result, indent=2))
    
    return 0 if result["success"] else 1

if __name__ == "__main__":
    exit(main())
