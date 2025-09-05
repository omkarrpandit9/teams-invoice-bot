# Windows Port Forwarding Setup for Teams Bot
# This script helps expose your local bot server for Teams integration

# Method 1: Use Windows Firewall and Router Port Forwarding
Write-Host "🔧 Windows Port Forwarding Setup for Teams Bot" -ForegroundColor Green
Write-Host ""

# Check if running as administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "⚠️  This script needs to run as Administrator for firewall configuration" -ForegroundColor Yellow
    Write-Host "   Please run PowerShell as Administrator and try again" -ForegroundColor Yellow
    Write-Host ""
}

Write-Host "🌐 Your Local Server Status:" -ForegroundColor Cyan
Write-Host "   - Local URL: http://localhost:8080" -ForegroundColor White
Write-Host "   - Local IP: http://192.168.1.10:8080" -ForegroundColor White
Write-Host "   - Webhook: http://localhost:8080/api/teams/invoice" -ForegroundColor White
Write-Host ""

Write-Host "🔧 Available Options:" -ForegroundColor Green
Write-Host ""

Write-Host "1. 🌐 Use Azure Cloud Shell (Recommended)" -ForegroundColor Yellow
Write-Host "   - Go to https://shell.azure.com" -ForegroundColor White
Write-Host "   - Upload your script and run it there" -ForegroundColor White
Write-Host "   - Get a public Azure URL automatically" -ForegroundColor White
Write-Host ""

Write-Host "2. 📱 Use GitHub Codespaces (Free)" -ForegroundColor Yellow
Write-Host "   - Create a GitHub repository with your code" -ForegroundColor White
Write-Host "   - Open in Codespaces" -ForegroundColor White
Write-Host "   - Get automatic port forwarding" -ForegroundColor White
Write-Host ""

Write-Host "3. 🏠 Configure Router Port Forwarding (Advanced)" -ForegroundColor Yellow
Write-Host "   - Log into your router admin panel" -ForegroundColor White
Write-Host "   - Forward external port 8080 to 192.168.1.10:8080" -ForegroundColor White
Write-Host "   - Use your public IP address" -ForegroundColor White
Write-Host ""

Write-Host "4. ☁️  Deploy to Free Cloud Service" -ForegroundColor Yellow
Write-Host "   - Railway.app (free tier)" -ForegroundColor White
Write-Host "   - Heroku (free tier)" -ForegroundColor White
Write-Host "   - Vercel (free)" -ForegroundColor White
Write-Host ""

# Get public IP
try {
    $publicIP = (Invoke-WebRequest -Uri "http://ifconfig.me/ip" -UseBasicParsing).Content.Trim()
    Write-Host "📡 Your Public IP Address: $publicIP" -ForegroundColor Cyan
    Write-Host "   If you configure port forwarding: http://$publicIP:8080/api/teams/invoice" -ForegroundColor White
} catch {
    Write-Host "📡 Could not detect public IP address" -ForegroundColor Red
}

Write-Host ""
Write-Host "🚀 Quick Start - Azure Cloud Shell:" -ForegroundColor Green
Write-Host "   1. Go to https://shell.azure.com" -ForegroundColor White
Write-Host "   2. Upload your teams_integration folder" -ForegroundColor White
Write-Host "   3. Run: python teams_bot_server.py" -ForegroundColor White
Write-Host "   4. Azure will give you a public URL automatically" -ForegroundColor White
Write-Host ""

Write-Host "Press any key to continue..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
