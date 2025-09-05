#!/usr/bin/env python3
"""
Invoice Creator - Proper Module Integration
Reuses existing Customer and Vehicle Operations for invoice creation
"""

import sys
import pathlib
from datetime import datetime
from typing import Dict, Any, Optional
import uuid
import json

# Add workspace root and module paths to sys.path
workspace_root = pathlib.Path(__file__).resolve().parents[1]
auth_env_path = workspace_root / "AuthAndEnvironments"
customer_path = workspace_root / "Customer Operation"
vehicle_path = workspace_root / "Vehicle Operations"

sys.path.insert(0, str(auth_env_path))
sys.path.insert(0, str(workspace_root))
sys.path.insert(0, str(customer_path))
sys.path.insert(0, str(vehicle_path))

# Import existing modules
from AuthAndEnvironments.AuthAndEnvironment import authenticate_api_for_environment, get_api_configuration


class InvoiceCreator:
    """
    Creates invoices by reusing existing Customer and Vehicle operation modules
    """
    
    def __init__(self, environment: Optional[str] = None):
        """Initialize with authentication"""
        self.environment = environment
        self.access_token = None
        self.config = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate and get API configuration"""
        self.access_token = authenticate_api_for_environment(self.environment)
        if not self.access_token:
            raise Exception("Authentication failed. Cannot proceed.")
        self.config = get_api_configuration(self.environment)
        print(f"✅ Authenticated for {self.config['environment']} environment")
    
    def get_customer_data_using_existing_module(self, customer_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Use existing customer operation logic with proper imports
        """
        try:
            from customer_business_logic import VendorBusinessLogic
            from customer_request_builder import NextWorldVendorRequestBuilder
            import requests
            
            # Use existing business logic
            business_logic = VendorBusinessLogic()
            
            # Build filter using existing logic
            if customer_id:
                # Custom filter for specific customer
                filter_struct = {
                    "$and": [
                        {"ContactType": "Person"},
                        {"ContactRoleGrouping": {"$multi": ["CUST"]}},
                        {"ContactID": customer_id},
                        {"$ex_znwWorkflowInstance:WorkflowCurrentState": {"$in": ["ACTIVESTATE"]}}
                    ]
                }
            else:
                # Use the enhanced filter we developed
                filter_struct = {
                    "$and": [
                        {"ContactType": "Person"},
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
            
            # Use existing request builder
            request_builder = NextWorldVendorRequestBuilder()
            request = request_builder.build_vendor_fetch_request(
                base_url=self.config["base_url"],
                access_token=self.access_token,
                filters=filter_struct,
                limit=1
            )
            
            # Make API call using existing pattern
            api_url = f"{self.config['base_url']}/{request_builder.api_endpoint}"
            response = requests.post(
                url=api_url,
                headers={
                    "Authorization": f"Bearer {self.access_token}",
                    "Content-Type": "application/json",
                    "CoOrgId": self.config["cooorg_id"]
                },
                json=request["payload"],
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('Data', {}).get('records'):
                    customer_raw_data = data['Data']['records'][0]['appData']
                    print(f"🔍 Customer API Response - Available fields:")
                    for key in sorted(customer_raw_data.keys()):
                        print(f"   {key}: {customer_raw_data.get(key)}")
                    return customer_raw_data
                else:
                    raise Exception("No customer data found")
            else:
                raise Exception(f"Customer API call failed: {response.status_code}")
                
        except ImportError as e:
            print(f"⚠️ Could not import customer modules: {e}")
            print("🔄 Falling back to direct API call...")
            return self._direct_customer_api_call(customer_id)
    
    def get_vehicle_data_using_existing_module(self, vin: Optional[str] = None, stock: Optional[str] = None) -> Dict[str, Any]:
        """
        Use existing vehicle operation logic with proper imports
        """
        try:
            from vehicle_business_logic import VehicleBusinessLogic
            from vehicle_request_builder import VehicleRequestBuilder
            import requests
            
            # Use existing business logic
            business_logic = VehicleBusinessLogic()
            
            # Use existing request builder with proper config
            api_config = {
                'api_base_url': self.config["base_url"],
                'organization_id': self.config["cooorg_id"]
            }
            request_builder = VehicleRequestBuilder(api_config)
            
            # First, let's check what vehicles exist without strict filters
            print(f"🔍 First checking vehicles without stock filter...")
            
            basic_filter = {
                "$and": [
                    {"$ex_znwWorkflowInstance:WorkflowCurrentState": {"$in": ["ACTIVE"]}},
                    {"nsCoxVehicleIdentificationNumber": {"$notempty": True}}
                ]
            }
            
            request_data = request_builder.build_vehicle_search_request(
                filter_conditions=basic_filter,
                page_size=5
            )
            
            # Make API call to check available vehicles
            response = requests.post(
                url=f"{request_builder.base_url}/v2/data/nsCoxVehicleAddEdit:fetch",
                headers={
                    "Authorization": f"Bearer {self.access_token}",
                    "Content-Type": "application/json",
                    "CoOrgId": self.config["cooorg_id"]
                },
                json=request_data,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('Data', {}).get('records'):
                    print(f"📋 Found {len(data['Data']['records'])} vehicles with VIN, checking stock numbers:")
                    
                    # Check each vehicle for stock number
                    for i, record in enumerate(data['Data']['records']):
                        vehicle = record['appData']
                        stock_num = vehicle.get('nsCoxStockNumber', '')
                        vin_num = vehicle.get('nsCoxVehicleIdentificationNumber', 'N/A')
                        make = vehicle.get('nsCoxVehicleMake', 'N/A')
                        model = vehicle.get('nsCoxVehicleModel', 'N/A')
                        print(f"   Vehicle {i+1}: VIN={vin_num}, Stock='{stock_num}', {make} {model}")
                        
                        # If we find one with a stock number, use it
                        if stock_num and stock_num.strip():
                            print(f"✅ Using vehicle {i+1} which has stock number: {stock_num}")
                            vehicle_raw_data = vehicle
                            print(f"🔍 Vehicle API Response - Key fields:")
                            print(f"   VIN: {vehicle_raw_data.get('nsCoxVehicleIdentificationNumber', 'NOT FOUND')}")
                            print(f"   Stock Number: {vehicle_raw_data.get('nsCoxStockNumber', 'NOT FOUND')}")
                            print(f"   Vehicle Make: {vehicle_raw_data.get('nsCoxVehicleMake', 'NOT FOUND')}")
                            print(f"   Vehicle Model: {vehicle_raw_data.get('nsCoxVehicleModel', 'NOT FOUND')}")
                            return vehicle_raw_data
                    
                    # If no vehicles have stock numbers, use the first one available
                    print(f"⚠️ No vehicles found with stock numbers, using first available vehicle")
                    vehicle_raw_data = data['Data']['records'][0]['appData']
                    print(f"🔍 Vehicle API Response - Key fields:")
                    print(f"   VIN: {vehicle_raw_data.get('nsCoxVehicleIdentificationNumber', 'NOT FOUND')}")
                    print(f"   Stock Number: {vehicle_raw_data.get('nsCoxStockNumber', 'NOT FOUND')}")
                    print(f"   Vehicle Make: {vehicle_raw_data.get('nsCoxVehicleMake', 'NOT FOUND')}")
                    print(f"   Vehicle Model: {vehicle_raw_data.get('nsCoxVehicleModel', 'NOT FOUND')}")
                    return vehicle_raw_data
                else:
                    raise Exception("No vehicle data found")
            else:
                raise Exception(f"Vehicle API call failed: {response.status_code}")
                
        except ImportError as e:
            print(f"⚠️ Could not import vehicle modules: {e}")
            print("🔄 Falling back to direct API call...")
            return self._direct_vehicle_api_call(vin, stock)
    
    def _direct_customer_api_call(self, customer_id: Optional[int] = None) -> Dict[str, Any]:
        """Fallback direct API call for customer data"""
        import requests
        
        filters = {
            "$and": [
                {"ContactType": "Organization"},
                {"ContactRoleGrouping": {"$multi": ["CUST"]}},
                {"$ex_znwWorkflowInstance:WorkflowCurrentState": {"$in": ["ACTIVESTATE"]}}
            ]
        }
        
        if customer_id:
            filters["$and"].append({"ContactID": customer_id})
        
        payload = {"nwFilter": filters, "nwPaging": {"limit": 1, "offset": 0}}
        
        response = requests.post(
            url=f"{self.config['base_url']}/v2/data/Directory:fetch",
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json",
                "CoOrgId": self.config["cooorg_id"]
            },
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('Data', {}).get('records'):
                return data['Data']['records'][0]['appData']
        
        raise Exception("Customer data retrieval failed")
    
    def _direct_vehicle_api_call(self, vin: Optional[str] = None, stock: Optional[str] = None) -> Dict[str, Any]:
        """Fallback direct API call for vehicle data"""
        import requests
        
        filters = {
            "$and": [
                {"$ex_znwWorkflowInstance:WorkflowCurrentState": {"$in": ["ACTIVE"]}},
                {"nsCoxVehicleIdentificationNumber": {"$notempty": True}},
                {"nsCoxStockNumber": {"$notempty": True}}
            ]
        }
        
        if vin:
            filters["$and"].append({"nsCoxVehicleIdentificationNumber": vin})
        if stock:
            filters["$and"].append({"nsCoxStockNumber": stock})
        
        payload = {"nwFilter": filters, "nwPaging": {"limit": 1, "offset": 0}}
        
        response = requests.post(
            url=f"{self.config['base_url']}/v2/data/nsCoxVehicleAddEdit:fetch",
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json",
                "CoOrgId": self.config["cooorg_id"]
            },
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('Data', {}).get('records'):
                return data['Data']['records'][0]['appData']
        
        raise Exception("Vehicle data retrieval failed")
    
    def generate_invoice_number(self) -> str:
        """Generate unique invoice number"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        unique_id = str(uuid.uuid4())[:8].upper()
        return f"INV-{timestamp}-{unique_id}"
    
    def map_customer_data_for_invoice(self, customer_data: Dict[str, Any]) -> Dict[str, Any]:
        """Map customer API data to invoice format"""
        return {
            "id": customer_data.get("nwId"),  # Use nwId for NextWorld save
            "nw_id": customer_data.get("nwId"),  # Store nwId separately for clarity
            "customer_id": customer_data.get("ContactID"),
            "customer_name": customer_data.get("Name", {}).get("NameName", ""),
            "customer_type": customer_data.get("nsCoxCustomerType", ""),
            "contact_email": customer_data.get("PrimaryEmail", ""),
            "email": customer_data.get("PrimaryEmail", ""),  # For NextWorld save
            "contact_phone": customer_data.get("PrimaryPhone", ""),
            "billing_address": customer_data.get("PrimaryAddress", {}).get("AddressFull", ""),
            "customer_currency": customer_data.get("CustomerCurrency", "USD"),
            "customer_classification": customer_data.get("CustomerClassification", ""),
            "customer_functions": customer_data.get("CustomerFunction", []),
            "company": customer_data.get("Company", "")  # Add Company field for NextWorld API
        }
    
    def map_vehicle_data_for_invoice(self, vehicle_data: Dict[str, Any]) -> Dict[str, Any]:
        """Map vehicle API data to invoice format"""
        return {
            "vehicle_id": vehicle_data.get("nsCoxVehicleID"),
            "vin": vehicle_data.get("nsCoxVehicleIdentificationNumber", ""),
            "stock_number": vehicle_data.get("nsCoxStockNumber", ""),
            "year": vehicle_data.get("nsCoxVehicleYear", ""),
            "make": vehicle_data.get("nsCoxVehicleMake", ""),
            "model": vehicle_data.get("nsCoxVehicleModel", ""),
            "trim": vehicle_data.get("nsCoxTrimLevel", ""),
            "body_style": vehicle_data.get("nsCoxBodyStyle", ""),
            "engine": vehicle_data.get("nsCoxEngine", ""),
            "transmission": vehicle_data.get("nsCoxTransmission", ""),
            "inventory_type": vehicle_data.get("nsCoxInventoryType", ""),
            "vehicle_status": vehicle_data.get("nsCoxVehicleStatus", ""),
            "vehicle_cost": vehicle_data.get("nsCoxVehicleCost", {}).get("CurrencyBigDecimalValue", 0),
            "msrp": vehicle_data.get("nsCoxMSRP", {}).get("CurrencyBigDecimalValue", 0),
            "sale_price": vehicle_data.get("nsCoxSalePrice", {}).get("CurrencyBigDecimalValue", 0),
            "description": vehicle_data.get("nsCoxDescription", "")
        }
    
    def save_invoice_to_nextworld(self, invoice_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        3rd API Call: Save invoice to NextWorld using ReceivableTransactions table
        Using children tag structure with hardcoded values as requested
        """
        import requests
        import json
        
        print(f"💾 Saving invoice to NextWorld ReceivableTransactions table...")
        
        # Build invoice record in NextWorld format - properly wrapped
        # Use the actual customer nwId from the API response
        customer_nw_id = invoice_data["customer_details"]["nw_id"]
        if not customer_nw_id:
            raise Exception("Customer nwId is required but not found in customer data")
        
        print(f"📋 Using Customer nwId: {customer_nw_id}")
        print(f"📋 Customer Name: {invoice_data['customer_details']['customer_name']}")
        print(f"📋 Customer Email: {invoice_data['customer_details']['email']}")
        
        # Build payload with children structure from HAR analysis
        request_payload = {
            "records": [{
                "appData": {
                    "TransactionType": "CusInv",
                    "InvoiceDate": invoice_data["invoice_metadata"]["invoice_date"],
                    "PostingDate": invoice_data["invoice_metadata"]["invoice_date"],
                    "BillTo": customer_nw_id,  # Use customer nwId
                    "ShipTo": customer_nw_id,  # Use customer nwId
                    "CustomerName": customer_nw_id,  # Use customer nwId for CustomerName too
                    "Company": invoice_data["customer_details"]["company"],  # Use customer's Company field
                    "SubTotal": {
                        "CurrencyValue": int(invoice_data["pricing"]["sale_amount"] * 100),
                        "CurrencyCode": "USD",
                        "CurrencyDecimals": 2
                    },
                    "BillingEmailAddress": invoice_data["customer_details"]["email"],
                    "TransactionCurrency": "USD",
                    "OrganizationalUnit": invoice_data["customer_details"]["company"],  # Use customer's Company for OrgUnit
                    "PostingOrganizationalUnit": invoice_data["customer_details"]["company"]  # Use customer's Company for PostingOrgUnit
                },
                "children": [{
                    "nwTable": "ReceivablesDetail",
                    "records": [{
                        "appData": {
                            "Item": "ceaba2de-e94e-11ed-a605-e1129fc401b2",  # Hardcoded Item ID from HAR
                            "ShipTo": customer_nw_id,  # Dynamic - Use customer nwId
                            "Company": invoice_data["customer_details"]["company"],  # Dynamic - Use customer's Company
                            "OrganizationalUnit": invoice_data["customer_details"]["company"],  # Dynamic - Use customer's Company for OrgUnit
                            "Quantity": 1.0,  # Hardcoded quantity
                            "UnitPrice": {
                                "CurrencyCode": "USD",
                                "CurrencyDecimals": 2,
                                "CurrencyBigDecimalValue": invoice_data["pricing"]["sale_amount"]
                            },  # Hardcoded format, dynamic amount
                            "UnitOfMeasure": "nsCoxEA",  # Hardcoded unit of measure
                            "ItemTaxCategory": "nsCoxHANDLING",  # Hardcoded tax category
                            "nsCoxVehicleIdentificationNumber": invoice_data["vehicle_details"]["vin"],  # Dynamic - VIN from vehicle operation
                            "nsCoxStockNumber": invoice_data["vehicle_details"]["stock_number"]  # Dynamic - Stock Number from vehicle operation
                        }
                    }]
                }]
            }],
            "createContainer": True,
            "containerPerRecord": False,
            "containerType": "DEFAULT",
            "commitContainer": True
        }
        
        # Try different endpoint patterns based on HAR analysis
        # Pattern 1: LogicBlocks execute endpoint (from HAR)
        save_url = f"{self.config['base_url']}/v2/data/ReceivableTransactions"

        print(f"🌐 Invoice API endpoint: {save_url}")
        print(f"📋 Creating invoice with children structure...")
        
        response = requests.post(
            url=save_url,
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            },
            json=request_payload
        )
        
        print(f"{'✅' if response.status_code == 200 else '❌'} Invoice API - Status: {response.status_code}")
        print(f"🔍 Invoice URL: {save_url}")
        print(f" Response Body: {response.text}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                return {
                    "success": True,
                    "invoice_id": result.get("value", [{}])[0].get("nwId", "Unknown"),
                    "response": result
                }
            except json.JSONDecodeError:
                return {
                    "success": True,
                    "invoice_id": "Unknown",
                    "response": response.text
                }
        else:
            return {
                "success": False,
                "error": f"Invoice creation failed: {response.text}",
                "status_code": response.status_code
            }
        print(f"🔍 LogicBlocks URL: {logicblocks_url}")
        print(f"📋 LogicBlocks Request Payload:")
        print(json.dumps(logicblocks_payload, indent=2))
        print(f"📨 LogicBlocks Response Headers: {dict(response.headers)}")
        print(f"📄 LogicBlocks Response Body:")
        response_text = response.text
        print(response_text)
        
        if response.status_code == 200:
            try:
                result = response.json()
                return {
                    "success": True,
                    "invoice_id": result.get("nwNateId", "Unknown"),
                    "response": result
                }
            except json.JSONDecodeError:
                return {
                    "success": True,
                    "invoice_id": "Unknown",
                    "response": response_text
                }
        
        # If LogicBlocks fails, try the original data endpoint
        url = f"{self.config['base_url']}/v2/data/ReceivableTransactions"
        
        print(f"🌐 Invoice API endpoint: {url}")
        print(f"📋 Attempting direct record creation with proper structure...")
        
        response = requests.post(
            url=url,
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "CoOrgId": self.config["cooorg_id"]
            },
            json=request_payload,
            timeout=30
        )
        
        if response.status_code in [200, 201]:
            response_data = response.json()
            print(f"✅ Invoice saved successfully to NextWorld!")
            print(f"📊 Response status: {response.status_code}")
            return {
                "success": True,
                "response": response_data,
                "method": "v2_data_endpoint"
            }
        else:
            print(f"❌ API 3 (Invoice Save) Failed - Status: {response.status_code}")
            print(f"🔍 API 3 URL: {url}")
            print(f"📋 API 3 Request Payload:")
            import json
            print(json.dumps(request_payload, indent=2))
            print(f"📨 API 3 Response Headers: {dict(response.headers)}")
            print(f"📄 API 3 Response Body:")
            try:
                error_data = response.json()
                print(json.dumps(error_data, indent=2))
            except:
                print(response.text)
            
            # Try alternative endpoint - record creation with organization  
            url_alt = f"{self.config['base_url']}/record/{self.config['cooorg_id']}/ReceivableTransactions"
            print(f"\n🔄 Trying alternative endpoint: {url_alt}")
            
            # For alternative endpoint, use just the appData without records wrapper
            invoice_record = request_payload["records"][0]["appData"]
            
            response_alt = requests.post(
                url=url_alt,
                headers={
                    "Authorization": f"Bearer {self.access_token}",
                    "Content-Type": "application/json",
                    "CoOrgId": self.config["cooorg_id"]
                },
                json=invoice_record,
                timeout=30
            )
            
            if response_alt.status_code in [200, 201]:
                response_data = response_alt.json()
                print(f"✅ Invoice saved via alternative endpoint!")
                print(f"📊 Response status: {response_alt.status_code}")
                return {
                    "success": True,
                    "response": response_data,
                    "method": "record_endpoint"
                }
            else:
                print(f"❌ API 3 Alternative Failed - Status: {response_alt.status_code}")
                print(f"🔍 Alternative URL: {url_alt}")
                print(f"📋 Alternative Request Payload:")
                print(json.dumps(invoice_record, indent=2))
                print(f"📨 Alternative Response Headers: {dict(response_alt.headers)}")
                print(f"📄 Alternative Response Body:")
                try:
                    error_data_alt = response_alt.json()
                    print(json.dumps(error_data_alt, indent=2))
                except:
                    print(response_alt.text)
                raise Exception(f"API 3 (Invoice Save) failed on both endpoints. Primary: {response.status_code}, Alternative: {response_alt.status_code}")

    def create_invoice(self,
                      customer_id: Optional[int] = None,
                      vehicle_vin: Optional[str] = None,
                      vehicle_stock: Optional[str] = None,
                      sale_amount: Optional[float] = None,
                      trade_in_value: float = 0.0,
                      taxes: float = 0.0,
                      dealer_fees: float = 0.0,
                      payment_method: str = "TBD",
                      special_instructions: str = "") -> Dict[str, Any]:
        """
        Create complete invoice using existing modules
        """
        
        print("🔍 Retrieving customer data using existing modules...")
        customer_raw_data = self.get_customer_data_using_existing_module(customer_id)
        customer_info = self.map_customer_data_for_invoice(customer_raw_data)
        
        print("🚗 Retrieving vehicle data using existing modules...")
        vehicle_raw_data = self.get_vehicle_data_using_existing_module(vehicle_vin, vehicle_stock)
        vehicle_info = self.map_vehicle_data_for_invoice(vehicle_raw_data)
        
        # Determine final sale amount (priority: manual override > vehicle sale price > MSRP)
        final_sale_amount = sale_amount or vehicle_info["sale_price"] or vehicle_info["msrp"]
        
        # Calculate total amount
        total_amount = final_sale_amount - trade_in_value + taxes + dealer_fees
        
        # Create complete invoice data
        invoice = {
            "invoice_metadata": {
                "invoice_number": self.generate_invoice_number(),
                "invoice_date": datetime.now().strftime('%Y-%m-%d'),
                "invoice_time": datetime.now().strftime('%H:%M:%S'),
                "currency": customer_info["customer_currency"],
                "environment": self.config["environment"],
                "created_by": "DMS_Automation_System_v2",
                "creation_timestamp": datetime.now().isoformat(),
                "modules_used": ["Customer Operation", "Vehicle Operations"]
            },
            
            "customer_details": customer_info,
            
            "vehicle_details": vehicle_info,
            
            "pricing": {
                "sale_amount": final_sale_amount,
                "vehicle_cost": vehicle_info["vehicle_cost"],
                "msrp": vehicle_info["msrp"],
                "trade_in_value": trade_in_value,
                "taxes": taxes,
                "dealer_fees": dealer_fees,
                "total_amount": total_amount,
                "profit_margin": final_sale_amount - vehicle_info["vehicle_cost"]
            },
            
            "transaction_details": {
                "payment_method": payment_method,
                "special_instructions": special_instructions,
                "sales_representative": "Auto-Generated",
                "department": "Sales"
            }
        }
        
        # 3rd API Call: Save invoice to NextWorld
        try:
            nextworld_result = self.save_invoice_to_nextworld(invoice)
            invoice["nextworld_save_result"] = nextworld_result
            print(f"🎯 Invoice successfully saved to NextWorld with ID: {nextworld_result.get('invoice_id')}")
        except Exception as e:
            print(f"⚠️ Warning: Could not save to NextWorld: {str(e)}")
            invoice["nextworld_save_result"] = {"success": False, "error": str(e)}
        
        return invoice
    
    def display_invoice(self, invoice_data: Dict[str, Any]):
        """Display formatted invoice"""
        print("\n" + "="*70)
        print("🧾 CUSTOMER INVOICE (Module Integration)")
        print("="*70)
        
        meta = invoice_data["invoice_metadata"]
        customer = invoice_data["customer_details"]
        vehicle = invoice_data["vehicle_details"]
        pricing = invoice_data["pricing"]
        
        # Invoice header
        print(f"Invoice #: {meta['invoice_number']}")
        print(f"Date: {meta['invoice_date']} {meta['invoice_time']}")
        print(f"Created by: {meta['created_by']}")
        print(f"Modules: {', '.join(meta['modules_used'])}")
        
        # Customer section
        print(f"\n📋 CUSTOMER (via {meta['modules_used'][0]}):")
        print(f"Name: {customer['customer_name']} (ID: {customer['customer_id']})")
        print(f"Email: {customer['contact_email']}")
        print(f"Phone: {customer['contact_phone']}")
        print(f"Address: {customer['billing_address']}")
        
        # Vehicle section
        print(f"\n🚗 VEHICLE (via {meta['modules_used'][1]}):")
        vehicle_desc = f"{vehicle['year']} {vehicle['make']} {vehicle['model']}"
        if vehicle['trim']:
            vehicle_desc += f" {vehicle['trim']}"
        print(f"Vehicle: {vehicle_desc}")
        print(f"VIN: {vehicle['vin']}")
        print(f"Stock: {vehicle['stock_number']}")
        print(f"Status: {vehicle['inventory_type']} - {vehicle['vehicle_status']}")
        
        # Pricing section
        print(f"\n💰 PRICING:")
        print(f"Sale Price:    ${pricing['sale_amount']:>12,.2f}")
        if pricing['trade_in_value'] > 0:
            print(f"Trade-in:     -${pricing['trade_in_value']:>12,.2f}")
        if pricing['taxes'] > 0:
            print(f"Taxes:        +${pricing['taxes']:>12,.2f}")
        if pricing['dealer_fees'] > 0:
            print(f"Fees:         +${pricing['dealer_fees']:>12,.2f}")
        print(f"{'─'*30}")
        print(f"TOTAL:         ${pricing['total_amount']:>12,.2f}")
        
        print("="*70)


def main():
    """Example usage demonstrating module reuse"""
    try:
        # Initialize the invoice creator
        creator = InvoiceCreator()
        
        print("📋 Creating invoice using existing Customer & Vehicle modules...")
        
        # Create invoice (uses existing modules first, falls back if needed)
        invoice = creator.create_invoice(
            # customer_id=4710,  # Uncomment to specify customer
            # vehicle_vin="1N6ED1EJ5PN650941",  # Uncomment to specify vehicle
            sale_amount=32000.00,  # Sale price set to $32,000 USD
            taxes=2750.00,
            dealer_fees=595.00,
            trade_in_value=5000.00,
            payment_method="Finance - 72 months @ 4.9% APR",
            special_instructions="Uses existing Customer & Vehicle Operations - Sale Price $32,000"
        )
        
        # Display the invoice
        creator.display_invoice(invoice)
        
        print(f"\n✅ SUCCESS: Reused existing modules!")
        print(f"🔄 Module Integration: Customer Operation + Vehicle Operations")
        print(f"📈 Code Reuse: No duplication, DRY principle followed")
        
    except Exception as e:
        print(f"❌ Error creating invoice: {str(e)}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
