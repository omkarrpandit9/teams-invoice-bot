# Multi-User Teams Copilot Integration Guide

## 🔧 Setup for Multiple Users in Same Teams Environment

### **1. Teams Channel Configuration**

#### **Option A: Shared Team Channel**
- Deploy to a **shared team channel** where all users have access
- Any team member can trigger invoice creation
- Responses appear in the channel for all to see

#### **Option B: Private/Direct Message Support**
- Configure for both channel and direct message triggers
- Each user gets private responses
- Better for sensitive invoice data

### **2. Power Automate Flow Setup for Multi-User**

```json
{
  "trigger": {
    "type": "Teams Message",
    "conditions": [
      {
        "field": "message_content", 
        "contains": ["create invoice", "generate invoice", "@Copilot invoice"]
      }
    ],
    "scope": "team_and_private_messages"
  },
  "user_context": {
    "capture_user_id": true,
    "capture_user_name": true,
    "capture_user_email": true
  }
}
```

### **3. User Authentication & Authorization**

#### **Authorized Users List** (Optional)
```python
AUTHORIZED_TEAMS_USERS = [
    "user1@company.com",
    "user2@company.com", 
    "omkar.pandit@coxmgmt-nonprod.com",
    # Add more authorized users
]

def is_user_authorized(teams_user_email):
    return teams_user_email.lower() in [user.lower() for user in AUTHORIZED_TEAMS_USERS]
```

### **4. Usage Examples for Different Users**

#### **User 1 (You - omkar.pandit@coxmgmt-nonprod.com):**
```
@Copilot create invoice with sale price $32000
```

#### **User 2 (Colleague):**
```
@Copilot generate invoice for $28,500 vehicle
```

#### **User 3 (Manager):**
```
@Copilot make invoice: sale $35K, tax $3K, fees $750
```

### **5. Response Format Per User**

Each user will receive personalized responses:

```
🧾 Invoice Created Successfully!

📋 Requested by: [User Display Name]
📧 User: user@company.com
🆔 User ID: abc123

Invoice #: INV-20250905153301-5DEF74CE
Customer: Qr78f8c Qr78f8c Qr78f8c  
Vehicle: 2025 NISSAN KICKS SR
Sale Price: $32,000.00
Total: $30,345.00

✅ Invoice saved to NextWorld system
📧 Customer notified at dinosaur@example.com
```

### **6. Command Line Testing for Different Users**

```bash
# Test as User 1
python teams_copilot_invoice_trigger.py --sale-price 32000 --teams-user-name "Omkar Pandit" --teams-user-id "omkar.pandit@coxmgmt-nonprod.com"

# Test as User 2  
python teams_copilot_invoice_trigger.py --sale-price 28500 --teams-user-name "John Doe" --teams-user-id "john.doe@company.com"

# Test as User 3
python teams_copilot_invoice_trigger.py --sale-price 35000 --teams-user-name "Jane Manager" --teams-user-id "jane.manager@company.com" --json-output
```

### **7. Security & Permissions**

#### **Teams App Permissions Required:**
- `Read/Write messages in channels`
- `Read user profiles`
- `Send notifications to users`
- `Access team member list`

#### **Power Automate Permissions:**
- `Execute scripts with user context`
- `Read Teams messages`
- `Send adaptive cards`
- `Access user information`

### **8. Deployment Steps**

1. **Install Teams App** in your organization
2. **Import Power Automate Flow** with multi-user configuration
3. **Deploy Script** to accessible server/automation platform
4. **Configure Permissions** for all team members
5. **Test with Different Users** using the command examples above

### **9. Benefits of Multi-User Setup**

✅ **Team Collaboration** - All authorized users can create invoices  
✅ **User Tracking** - Every invoice tracks who created it  
✅ **Personalized Responses** - Each user gets custom notifications  
✅ **Audit Trail** - Complete history of who created what  
✅ **Role-Based Access** - Optional user authorization controls  

### **10. Troubleshooting**

#### **Common Issues:**
- **"Permission Denied"** → Check Teams app permissions
- **"User Not Found"** → Verify user is in the same Teams tenant
- **"Flow Not Triggering"** → Check message patterns and triggers
- **"Script Fails"** → Verify user context is being passed correctly

#### **Debug Commands:**
```bash
# Test user context
python teams_copilot_invoice_trigger.py --teams-user-name "Test User" --json-output

# Check permissions
python teams_copilot_invoice_trigger.py --help
```
