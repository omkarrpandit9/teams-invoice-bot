# Alternative Methods to Expose Your Teams Bot (No ngrok needed)

## 🌟 Recommended Options (Free & Easy)

### Option 1: Railway.app (Easiest - 5 minutes setup)

1. **Create Railway account**: https://railway.app (free)
2. **Connect your GitHub**:
   - Create a GitHub repo with your code
   - Connect Railway to GitHub
3. **Deploy**:
   - Railway auto-detects Python
   - Uses the `Procfile` and `railway.toml` we created
   - Gives you a URL like: `https://your-app.railway.app`

4. **Teams webhook URL**: `https://your-app.railway.app/api/teams/invoice`

### Option 2: GitHub Codespaces (Free for GitHub users)

1. **Create GitHub repository** with your teams_integration folder
2. **Open in Codespaces**:
   - Go to your repo → Click "Code" → "Codespaces" → "Create codespace"
3. **Run your server**:
   ```bash
   cd teams_integration
   python teams_bot_server.py
   ```
4. **Get public URL**:
   - Codespaces automatically forwards port 8080
   - Click "Ports" tab → Get the forwarded URL
   - Format: `https://abc123-8080.preview.app.github.dev`

### Option 3: Replit (Browser-based, Free)

1. **Go to**: https://replit.com
2. **Create new Python repl**
3. **Upload your files**:
   - Upload `teams_bot_server.py` and dependencies
4. **Install packages**:
   ```bash
   pip install flask requests
   ```
5. **Run**:
   - Replit gives you a public URL automatically
   - Format: `https://your-repl-name.your-username.repl.co`

### Option 4: Vercel (Free, Serverless)

1. **Install Vercel CLI**:
   ```bash
   npm install -g vercel
   ```
   (If you don't have npm, skip to Option 5)

2. **Deploy**:
   ```bash
   vercel
   ```

### Option 5: Azure Cloud Shell (Microsoft, Free)

1. **Go to**: https://shell.azure.com
2. **Upload your teams_integration folder**
3. **Run your server**:
   ```bash
   cd teams_integration
   python teams_bot_server.py
   ```
4. **Azure provides automatic URL**

## 🏠 Local Network Options

### Option 6: Router Port Forwarding (If you control your router)

1. **Find your router's admin page** (usually 192.168.1.1)
2. **Login** with admin credentials
3. **Port Forwarding section**:
   - External Port: 8080
   - Internal IP: 192.168.1.10
   - Internal Port: 8080
   - Protocol: TCP
4. **Your public URL**: `http://YOUR_PUBLIC_IP:8080/api/teams/invoice`

### Option 7: Windows IIS (Advanced)

If you have IIS installed:
1. Configure reverse proxy to localhost:8080
2. Enable external access through Windows Firewall

## 🚀 Quick Start Guide - Railway.app (Recommended)

### Step 1: Prepare Your Code
```bash
# Your current structure is ready!
# Files needed:
# ✅ teams_bot_server.py
# ✅ teams_copilot_enhanced.py  
# ✅ user_mapping.json
# ✅ Procfile
# ✅ requirements.txt
```

### Step 2: Deploy to Railway
1. Go to https://railway.app
2. Sign up with GitHub
3. "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Railway auto-deploys and gives you a URL

### Step 3: Configure Teams
- **Bot endpoint**: `https://your-app.railway.app/api/teams/invoice`

## 🧪 Test Your Deployed Bot

Once deployed, test with curl:
```bash
curl -X POST https://your-deployed-url/api/teams/invoice \
  -H "Content-Type: application/json" \
  -d '{
    "from": {"userPrincipalName": "Omkar.Pandit@coxautoinc.com"},
    "text": "create customer invoice with sale price $35000"
  }'
```

## ✅ Current Status
- ✅ **Bot server code**: Ready
- ✅ **Invoice integration**: Working
- ✅ **User mapping**: Configured
- ✅ **Deployment files**: Created (Procfile, railway.toml)
- 🔧 **Next**: Choose deployment method and get public URL

## 💡 Recommendation
**Use Railway.app** - it's the fastest and most reliable free option that works well with Teams webhooks.
