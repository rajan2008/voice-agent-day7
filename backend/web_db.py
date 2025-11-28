from flask import Flask, jsonify, render_template_string
import sys
import os
sys.path.append('src')
from database import FraudDatabase

app = Flask(__name__)
db = FraudDatabase()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Fraud Cases - Live Database</title>
    <style>
        body { font-family: Arial; margin: 20px; }
        .case { border: 1px solid #ccc; margin: 10px 0; padding: 15px; border-radius: 5px; }
        .pending { background-color: #fff3cd; }
        .safe { background-color: #d4edda; }
        .fraud { background-color: #f8d7da; }
        .status { font-weight: bold; }
        h1 { color: #333; }
    </style>
    <script>
        function refreshData() {
            fetch('/api/cases')
                .then(response => response.json())
                .then(data => {
                    const container = document.getElementById('cases');
                    container.innerHTML = '';
                    
                    data.forEach(case_ => {
                        const div = document.createElement('div');
                        let cssClass = 'case ';
                        if (case_.status === 'confirmed_safe') cssClass += 'safe';
                        else if (case_.status === 'confirmed_fraud') cssClass += 'fraud';
                        else cssClass += 'pending';
                        
                        div.className = cssClass;
                        div.innerHTML = `
                            <h3>${case_.userName} (${case_.id})</h3>
                            <p><strong>Card:</strong> ${case_.cardType} ending ${case_.cardEnding}</p>
                            <p><strong>Transaction:</strong> ${case_.transactionName} - ${case_.transactionAmount}</p>
                            <p><strong>Location:</strong> ${case_.transactionLocation}</p>
                            <p><strong>Time:</strong> ${case_.transactionTime}</p>
                            <p class="status">Status: ${case_.status.toUpperCase()}</p>
                            ${case_.outcome ? `<p><strong>Outcome:</strong> ${case_.outcome}</p>` : ''}
                            ${case_.outcomeNote ? `<p><strong>Note:</strong> ${case_.outcomeNote}</p>` : ''}
                        `;
                        container.appendChild(div);
                    });
                });
        }
        
        setInterval(refreshData, 2000);
        window.onload = refreshData;
    </script>
</head>
<body>
    <h1>SecureBank - Fraud Cases Database (Live)</h1>
    <p>Auto-refreshing every 2 seconds...</p>
    <div id="cases"></div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/cases')
def get_cases():
    cases = db.get_all_fraud_cases()
    return jsonify([{
        'id': case.id,
        'userName': case.userName,
        'cardType': case.cardType,
        'cardEnding': case.cardEnding,
        'transactionName': case.transactionName,
        'transactionAmount': case.transactionAmount,
        'transactionLocation': case.transactionLocation,
        'transactionTime': case.transactionTime,
        'status': case.status,
        'outcome': case.outcome,
        'outcomeNote': case.outcomeNote
    } for case in cases])

if __name__ == '__main__':
    print("Starting Web Database Viewer...")
    print("Open: http://localhost:5000")
    app.run(debug=True, port=5000)