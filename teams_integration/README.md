# Teams Copilot Integration for Invoice Creation

## Setup Instructions

### 1. Power Automate Flow Setup
1. Import the `power_automate_flow.json` into Power Automate
2. Configure the trigger to respond to Teams Copilot requests
3. Update the script path to match your system
4. Test the flow with sample data

### 2. Teams Copilot Commands

#### Basic Invoice Creation
```
@Copilot create invoice with sale price $32000
```

#### Advanced Invoice Creation
```
@Copilot create invoice:
- Sale price: $35000
- Taxes: $3000  
- Fees: $750
- Trade-in: $6000
- Customer ID: 238995
```

#### Quick Invoice
```
@Copilot generate invoice for $30000 vehicle sale
```

### 3. Natural Language Examples

Users can ask Teams Copilot:

- "Create a customer invoice for a $32,000 vehicle sale"
- "Generate an invoice with sale price $28,500, taxes $2,400, and trade-in $4,500"  
- "Make an invoice for customer 238995 with VIN 3N8AP6DA1SL338328"
- "Create invoice: sale $31K, tax $2.7K, fees $600, trade-in $5K"

### 4. Response Format

Teams Copilot will respond with:

```
🧾 Invoice Created Successfully!

Invoice #: INV-20250905153301-5DEF74CE
Customer: Qr78f8c Qr78f8c Qr78f8c
Vehicle: 2025 NISSAN KICKS SR
Sale Price: $32,000.00
Total Amount: $30,345.00

✅ Invoice saved to NextWorld system
📧 Customer notified at dinosaur@example.com
```

## Command Line Usage

You can also test the script directly:

```bash
# Basic usage
python teams_copilot_invoice_trigger.py --sale-price 32000

# Advanced usage
python teams_copilot_invoice_trigger.py --sale-price 35000 --taxes 3000 --fees 750 --trade-in 6000 --customer-id 238995

# JSON output for automation
python teams_copilot_invoice_trigger.py --sale-price 30000 --json-output
```

## Integration Benefits

✅ **Natural Language**: Ask in plain English
✅ **Real-time**: Instant invoice creation
✅ **Integrated**: Works within Teams chat
✅ **Automated**: No manual script execution
✅ **Flexible**: Support for custom parameters
✅ **Responsive**: Rich card responses with details
