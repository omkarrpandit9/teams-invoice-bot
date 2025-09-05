# Teams Developer Portal Bot Configuration Guide

## Step-by-Step Setup for Teams Bot Endpoint

### Phase 1: Start Your Local Server

1. **Start the bot server** (already running):
   ```bash
   cd teams_integration
   python teams_bot_server.py
   ```
   
2. **Verify server is running**:
   - ✅ Server running on: http://localhost:8080
   - ✅ Webhook endpoint: http://localhost:8080/api/teams/invoice
   - ✅ Health check: http://localhost:8080/api/health

### Phase 2: Expose Local Server to Internet

Since Teams needs to reach your local server, you need to expose it:

#### Option A: Using ngrok (Recommended)
1. **Install ngrok**: https://ngrok.com/download
2. **Run ngrok**: `ngrok http 8080`
3. **Copy the HTTPS URL** (e.g., `https://abc123.ngrok.io`)

#### Option B: Using Visual Studio Code Tunnels
1. **Install Code CLI**: `code tunnel --help`
2. **Create tunnel**: `code tunnel`
3. **Get the HTTPS URL**

### Phase 3: Teams Developer Portal Configuration

1. **Go to Teams Developer Portal**:
   - Visit: https://dev.teams.microsoft.com
   - Sign in with your Microsoft account

2. **Create New App**:
   - Click **"Apps"** → **"New app"**
   - App name: `Invoice Creator Bot`
   - Short description: `Create customer invoices in Cox system`
   - Developer name: `Your Name`

3. **Configure Bot**:
   - Go to **"App features"** → **"Bot"**
   - Click **"Create your first bot app"**
   - Bot name: `InvoiceCreatorBot`
   - Select **"Personal and Team and GroupChat"**

4. **Set Bot Endpoint**:
   - **Messaging endpoint**: `https://YOUR_NGROK_URL.ngrok.io/api/teams/invoice`
   - Replace `YOUR_NGROK_URL` with your actual ngrok URL
   - Example: `https://abc123.ngrok.io/api/teams/invoice`

5. **Configure Commands**:
   - Go to **"Commands"** under Bot section
   - Add command:
     - **Command**: `invoice`
     - **Description**: `Create customer invoice`
     - **Should this command be triggered in a text**: ✅ Yes

6. **Set Permissions**:
   - **Scopes**: Select **"Personal"**, **"Team"**, **"GroupChat"**

### Phase 4: Test the Bot

1. **Install in Teams**:
   - Click **"Publish"** → **"Publish to your org"**
   - Or use **"Preview in Teams"** for testing

2. **Test Commands in Teams**:
   ```
   @InvoiceCreatorBot create customer invoice
   @InvoiceCreatorBot create invoice with sale price $35000
   ```

### Phase 5: Production Deployment (Optional)

For production use, deploy to a cloud service:

#### Azure App Service:
1. Create Azure App Service
2. Deploy the `teams_bot_server.py`
3. Update Teams bot endpoint to Azure URL

#### Heroku:
1. Create Heroku app
2. Deploy with Procfile: `web: python teams_integration/teams_bot_server.py`
3. Update bot endpoint

## Current Status:
- ✅ **Local server**: Running on port 8080
- ✅ **Invoice system**: Fully integrated
- ✅ **User mapping**: Configured for your Teams ID
- 🔧 **Next step**: Set up ngrok and configure Teams Developer Portal

## Webhook URL Format:
```
https://YOUR_DOMAIN/api/teams/invoice
```

## Expected Teams Response Format:
When you send a message like "create customer invoice", the bot will respond with:
```
✅ Invoice Created Successfully!

📋 Invoice Details:
• Invoice #: INV-20250905232047-9629E342
• Customer: Qr78f8c Qr78f8c Qr78f8c
• Vehicle: 2025 NISSAN KICKS
• Total Amount: $30,345.00

🎯 Created by: Omkar Pandit
🕐 Timestamp: 2025-09-05 23:20:47

✨ Your invoice has been saved to the Cox NextWorld ERP system!
```
