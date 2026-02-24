"""
Quick Odoo connection test
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.odoo_integration import OdooIntegration

def main():
    print("="*60)
    print("ODOO QUICK TEST")
    print("="*60)
    
    logger = Logger()
    file_manager = FileManager()
    odoo = OdooIntegration(logger, file_manager)
    
    if not odoo.enabled:
        print("[FAIL] Odoo integration is not enabled")
        print("\nSet these in .env:")
        print("  ODOO_URL=http://localhost:8069")
        print("  ODOO_DB=odoo_db")
        print("  ODOO_USERNAME=admin")
        print("  ODOO_PASSWORD=admin")
        print("\nThen start Odoo:")
        print("  python odoo_launcher.py")
        return 1
    
    print("\nChecking connection...")
    is_connected = odoo.check_connection()
    
    if is_connected:
        print("[OK] Connected to Odoo!")
        
        # Try to fetch partners
        print("\nFetching partners...")
        partners = odoo.search_partner([], limit=5)
        
        if partners:
            print(f"[OK] Found {len(partners)} partners:")
            for p in partners[:5]:
                print(f"  - {p.get('name', 'Unknown')}")
        else:
            print("[INFO] No partners found")
        
        print("\n[OK] Odoo is working correctly!")
        return 0
    else:
        print("[FAIL] Cannot connect to Odoo")
        print("\nTroubleshooting:")
        print("1. Start Odoo: python odoo_launcher.py")
        print("2. Or use mock server: python mock_odoo_server.py")
        print("3. Check .env credentials")
        return 1

if __name__ == "__main__":
    sys.exit(main())
