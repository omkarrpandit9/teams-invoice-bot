# Teams Invoice Bot for Cox ERP System

## 🤖 Overview
A Microsoft Teams bot that creates customer invoices in the Cox NextWorld ERP system. Integrates Teams user identity with Cox system authentication.

## ✨ Features
- **Teams Integration**: Create invoices directly from Microsoft Teams
- **User Mapping**: Automatic mapping between Teams and Cox user identities
- **Invoice Creation**: Full integration with Cox Vehicle API and NextWorld ERP
- **Audit Logging**: Complete transaction trails
- **Multi-environment Support**: E2ENext, Production, TestPartner environments

## 🚀 Quick Start

### 1. Deploy to Railway.app
1. Fork this repository
2. Go to [Railway.app](https://railway.app)
3. Connect your GitHub account
4. Deploy this repository
5. Get your webhook URL: `https://your-app.railway.app/api/teams/invoice`

### 2. Configure Teams Bot
1. Go to [Teams Developer Portal](https://dev.teams.microsoft.com)
2. Create new app with bot feature
3. Set webhook endpoint to your Railway URL
4. Install bot in your Teams environment

### 3. Use in Teams
```
@YourBot create customer invoice
@YourBot create invoice with sale price $35000
```

## 📁 Project Structure
```
├── teams_integration/
│   ├── teams_bot_server.py          # Main webhook server
│   ├── teams_copilot_enhanced.py    # Enhanced Teams integration
│   ├── user_mapping.json            # User identity mapping
│   └── requirements.txt             # Python dependencies
├── AuthAndEnvironments/             # Authentication & config
├── Customer Operation/              # Customer business logic
├── Vehicle Operations/              # Vehicle business logic
├── InvoiceCreation/                 # Invoice creation module
├── Procfile                        # Railway deployment config
└── railway.toml                    # Railway settings
```

## 🔧 Configuration

### Environment Variables
- `PORT`: Server port (default: 8080)

### User Mapping
Edit `teams_integration/user_mapping.json` to map Teams users to Cox credentials:
```json
{
  "users": {
    "teams.user@company.com": {
      "cox_user_id": "cox.user@coxmgmt-nonprod.com",
      "display_name": "User Name",
      "permissions": ["create_invoice", "view_reports"],
      "environment": "E2ENext"
    }
  }
}
```

## 🌐 API Endpoints
- `POST /api/teams/invoice` - Teams webhook endpoint
- `GET /api/health` - Health check
- `GET /` - Service information

## 🏗️ Development

### Local Setup
1. Clone repository
2. Install dependencies: `pip install -r teams_integration/requirements.txt`
3. Configure authentication in `AuthAndEnvironments/local_config.py`
4. Run server: `python teams_integration/teams_bot_server.py`

### Testing
```bash
curl -X POST http://localhost:8080/api/teams/invoice \
  -H "Content-Type: application/json" \
  -d '{
    "from": {"userPrincipalName": "user@company.com"},
    "text": "create customer invoice with sale price $35000"
  }'
```

## 📋 Dependencies
- Flask: Web server framework
- Requests: HTTP client for API calls
- Cox Vehicle API integration
- NextWorld ERP system integration

## 🔐 Security
- User authentication through Cox system
- Identity mapping validation
- Audit logging for all transactions
- Environment-based access control

## 📞 Support
For issues or questions, check the documentation in the `teams_integration/` folder:
- `TEAMS_BOT_SETUP.md` - Detailed setup guide
- `DEPLOYMENT_ALTERNATIVES.md` - Alternative deployment methods
- `MULTI_USER_SETUP.md` - Multi-user configuration

## 🏢 Cox Integration
This bot integrates with:
- **Cox Vehicle API**: E2ENext environment
- **NextWorld ERP**: ReceivableTransactions table
- **Avalara Tax System**: Automatic tax calculation
- **Nissan Company Configuration**: Vehicle and customer data
