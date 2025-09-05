# Simple Power Automate Setup for Teams Copilot

## Quick Setup Steps:

### 1. Create New Automated Flow
- Go to https://make.powerautomate.com
- Click "Create" → "Automated cloud flow"
- Name: "Teams Invoice Creator"
- Trigger: "When a Microsoft Teams message is posted"

### 2. Flow Structure:
```
1. Trigger: When a Microsoft Teams message is posted
2. Condition: triggerBody()?['text'] contains "create customer invoice"
3. HTTP Action: Call your Python script
4. Parse JSON: Handle response
5. Reply: Post message back to Teams
```

### 3. HTTP Action Configuration:
**Method**: POST
**URI**: http://your-server/invoke-script (or local endpoint)
**Headers**: 
```json
{
  "Content-Type": "application/json"
}
```
**Body**:
```json
{
  "teams_user": "@{triggerBody()?['from']?['userPrincipalName']}",
  "sale_price": "32000",
  "message": "@{triggerBody()?['text']}"
}
```

### 4. Response Parsing Schema:
```json
{
  "type": "object",
  "properties": {
    "success": {"type": "boolean"},
    "invoice_number": {"type": "string"},
    "total_amount": {"type": "number"},
    "customer_name": {"type": "string"},
    "message": {"type": "string"}
  }
}
```

### 5. Teams Reply Message:
```
✅ @{body('Parse_JSON')?['message']}

📋 Invoice: @{body('Parse_JSON')?['invoice_number']}
💰 Total: $@{body('Parse_JSON')?['total_amount']}
👤 Customer: @{body('Parse_JSON')?['customer_name']}
```

## Alternative: Use Teams App Studio

1. Install **App Studio** in Teams
2. Create a new **Message Extension**
3. Point it to your Python script endpoint
4. Configure the commands

## Note:
The Python script is ready and tested. You just need to:
1. Host it on a server (or use ngrok for testing)
2. Create the Power Automate flow
3. Connect them together
