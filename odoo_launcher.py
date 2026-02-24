#!/usr/bin/env python3
"""
Odoo Setup and Launcher for Personal AI Employee System
"""
import os
import sys
import subprocess
import webbrowser
import time
from pathlib import Path

def check_odoo_installed():
    """Check if Odoo is installed"""
    try:
        import odoo
        return True
    except ImportError:
        return False

def install_odoo():
    """Install Odoo"""
    print("Installing Odoo...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "odoo"])
    print("Odoo installed successfully!")

def create_odoo_config():
    """Create Odoo configuration file"""
    config_content = """
[options]
admin_passwd = admin
db_host = False
db_port = False
db_user = odoo
db_password = odoo
data_dir = odoo_data
addons_path = odoo/addons
logfile = odoo.log
log_level = info
http_port = 8069
"""
    with open('odoo.conf', 'w') as f:
        f.write(config_content)
    print("Odoo configuration created!")

def start_odoo_server():
    """Start Odoo server"""
    print("="*60)
    print("    Starting Odoo Server for Personal AI Employee")
    print("="*60)
    print()
    
    # Create odoo data directory
    Path('odoo_data').mkdir(exist_ok=True)
    
    # Create config
    create_odoo_config()
    
    print("Starting Odoo...")
    print("URL: http://localhost:8069")
    print("Database: odoo_db")
    print("Username: admin")
    print("Password: admin")
    print()
    print("Opening in browser...")
    
    # Open browser
    webbrowser.open('http://localhost:8069')
    
    # Start Odoo
    try:
        import odoo
        odoo.main(['-c', 'odoo.conf', '--database', 'odoo_db'])
    except Exception as e:
        print(f"Error starting Odoo: {e}")
        print()
        print("Alternative: Use Docker to run Odoo")
        print("Run: docker run -d -p 8069:8069 odoo:16.0")

def main():
    """Main function"""
    print("="*60)
    print("    Odoo Setup for Personal AI Employee")
    print("="*60)
    print()
    
    # Check if Odoo is installed
    if not check_odoo_installed():
        print("Odoo is not installed!")
        print()
        response = input("Do you want to install Odoo? (y/n): ")
        if response.lower() == 'y':
            install_odoo()
        else:
            print()
            print("You can install Odoo manually:")
            print("pip install odoo")
            print()
            print("Or use Docker:")
            print("docker run -d -p 8069:8069 odoo:16.0")
            return
    
    # Start Odoo
    start_odoo_server()

if __name__ == '__main__':
    main()
