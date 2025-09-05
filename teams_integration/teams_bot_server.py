#!/usr/bin/env python3
"""
Teams Bot Server - Web endpoint for Teams Developer Portal integration
Receives Teams bot requests and calls the invoice creation system
"""

from flask import Flask, request, jsonify
import subprocess
import json
import os
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

@app.route('/api/teams/invoice', methods=['POST'])
def teams_invoice_webhook():
    """
    Webhook endpoint for Teams bot requests
    Teams Developer Portal will call this endpoint
    """
    try:
        # Get request data from Teams
        teams_data = request.get_json()
        logger.info(f"Received Teams request: {teams_data}")
        
        # Extract user information
        teams_user = teams_data.get('from', {}).get('userPrincipalName', 'unknown@teams.com')
        message_text = teams_data.get('text', '').lower()
        
        # Parse sale price from message (default to 32000)
        sale_price = 32000
        if 'sale price' in message_text or 'price' in message_text:
            # Extract price from text like "create invoice with sale price $35000"
            import re
            price_match = re.search(r'\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', message_text)
            if price_match:
                sale_price = int(float(price_match.group(1).replace(',', '')))
        
        # Build command to call enhanced Teams script
        script_path = os.path.join(os.path.dirname(__file__), 'teams_copilot_enhanced.py')
        command = [
            'python', 
            script_path,
            '--sale-price', str(sale_price),
            '--teams-user', teams_user,
            '--json-output'
        ]
        
        logger.info(f"Executing command: {' '.join(command)}")
        
        # Execute the invoice creation script
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            cwd=os.path.dirname(os.path.dirname(__file__))
        )
        
        if result.returncode == 0:
            # Parse JSON output from the script
            try:
                # Extract JSON from the output (it's at the end)
                output_lines = result.stdout.strip().split('\n')
                json_output = None
                
                # Find the JSON response (usually the last line)
                for line in reversed(output_lines):
                    try:
                        json_output = json.loads(line)
                        break
                    except json.JSONDecodeError:
                        continue
                
                if json_output:
                    # Format response for Teams
                    invoice_num = json_output.get('invoice_number', 'Unknown')
                    total_amount = json_output.get('total_amount', 0)
                    customer_name = json_output.get('customer_name', 'Unknown')
                    vehicle_info = json_output.get('vehicle_info', 'Unknown')
                    
                    teams_response = {
                        "type": "message",
                        "text": f"""✅ **Invoice Created Successfully!**

📋 **Invoice Details:**
• Invoice #: {invoice_num}
• Customer: {customer_name}
• Vehicle: {vehicle_info}
• Total Amount: ${total_amount:,.2f}

🎯 Created by: {json_output.get('display_name', 'Teams User')}
🕐 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

✨ Your invoice has been saved to the Cox NextWorld ERP system!"""
                    }
                else:
                    teams_response = {
                        "type": "message", 
                        "text": "✅ Invoice created successfully, but response format was unexpected."
                    }
                    
            except Exception as parse_error:
                logger.error(f"Error parsing script output: {parse_error}")
                teams_response = {
                    "type": "message",
                    "text": "✅ Invoice creation completed, but there was an issue formatting the response."
                }
        else:
            # Handle script execution error
            logger.error(f"Script execution failed: {result.stderr}")
            teams_response = {
                "type": "message",
                "text": f"❌ Invoice creation failed: {result.stderr[:200]}..."
            }
            
        return jsonify(teams_response)
        
    except Exception as e:
        logger.error(f"Webhook error: {str(e)}")
        return jsonify({
            "type": "message",
            "text": f"❌ Error processing request: {str(e)}"
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Teams Invoice Bot"
    })

@app.route('/', methods=['GET'])
def home():
    """Home endpoint with service info"""
    return jsonify({
        "service": "Teams Invoice Bot Server",
        "version": "1.0.0",
        "endpoints": {
            "webhook": "/api/teams/invoice (POST)",
            "health": "/api/health (GET)"
        },
        "description": "Webhook server for Teams bot integration with Cox invoice system"
    })

if __name__ == '__main__':
    # Get port from environment or default to 8080
    port = int(os.environ.get('PORT', 8080))
    
    print(f"""
🤖 Teams Invoice Bot Server Starting...
🌐 Webhook URL: http://localhost:{port}/api/teams/invoice
📊 Health Check: http://localhost:{port}/api/health
🏠 Home: http://localhost:{port}
    """)
    
    # Run the Flask server
    app.run(host='0.0.0.0', port=port, debug=False)
