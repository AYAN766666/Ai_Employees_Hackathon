#!/usr/bin/env python3
"""
Simple Odoo Mock Server for testing Personal AI Employee integration.
This creates a basic Odoo-like API for demonstration purposes.
"""
import os
import json
from flask import Flask, request, jsonify
from datetime import datetime
import threading

app = Flask(__name__)

# Mock Odoo database
mock_db = {
    'partners': [],
    'invoices': [],
    'products': [],
    'users': [{'id': 1, 'name': 'Admin', 'login': 'admin'}]
}

# Authentication
ODOO_ADMIN_PASSWD = 'admin'
sessions = {}

@app.route('/xmlrpc/2/common', methods=['POST'])
def common_api():
    """Mock Odoo common API"""
    data = request.get_json() if request.is_json else {}
    
    if data.get('method') == 'authenticate':
        params = data.get('params', {})
        db = params.get('db')
        username = params.get('login')
        password = params.get('password')
        
        if username == 'admin' and password == 'admin':
            return jsonify({'result': 1, 'error': None})
        else:
            return jsonify({'result': False, 'error': 'Authentication failed'})
    
    return jsonify({'result': None})

@app.route('/xmlrpc/2/object', methods=['POST'])
def object_api():
    """Mock Odoo object API"""
    data = request.get_json() if request.is_json else {}
    params = data.get('params', {})
    
    model = params.get('model')
    method = params.get('method')
    args = params.get('args', [])
    kwargs = params.get('kwargs', {})
    
    result = None
    
    if model == 'res.partner':
        if method == 'create':
            partner_id = len(mock_db['partners']) + 1
            partner = {'id': partner_id, **args[0] if args else {}}
            mock_db['partners'].append(partner)
            result = partner_id
            
        elif method == 'search':
            result = [p['id'] for p in mock_db['partners']]
            
        elif method == 'read':
            result = mock_db['partners']
    
    elif model == 'account.move':
        if method == 'create':
            invoice_id = len(mock_db['invoices']) + 1
            invoice = {
                'id': invoice_id,
                'move_type': 'out_invoice',
                'state': 'draft',
                'created_at': datetime.now().isoformat(),
                **args[0] if args else {}
            }
            mock_db['invoices'].append(invoice)
            result = invoice_id
            
        elif method == 'action_post':
            for inv_id in args[0] if args else []:
                for inv in mock_db['invoices']:
                    if inv['id'] == inv_id:
                        inv['state'] = 'posted'
            result = True
    
    elif model == 'account.payment.register':
        if method == 'create':
            result = {'id': len(mock_db['invoices'])}
    
    return jsonify({'result': result})

@app.route('/web/login', methods=['POST'])
def web_login():
    """Mock web login"""
    return jsonify({'success': True})

@app.route('/status', methods=['GET'])
def status():
    """Show Odoo mock status"""
    return jsonify({
        'status': 'running',
        'database': 'odoo_db',
        'partners': len(mock_db['partners']),
        'invoices': len(mock_db['invoices']),
        'timestamp': datetime.now().isoformat()
    })

def run_mock_odoo():
    """Run the mock Odoo server"""
    print("="*60)
    print("    Mock Odoo Server for Personal AI Employee")
    print("="*60)
    print()
    print("Starting Mock Odoo Server...")
    print("URL: http://localhost:8069")
    print("Database: odoo_db")
    print("Username: admin")
    print("Password: admin")
    print()
    print("Press Ctrl+C to stop")
    print("="*60)
    
    # Open in browser
    import webbrowser
    webbrowser.open('http://localhost:8069')
    print("[OK] Opened Odoo in browser")
    
    # Run Flask app
    app.run(host='0.0.0.0', port=8069, debug=False)

if __name__ == '__main__':
    run_mock_odoo()
