"""
Test script to verify the Personal AI Employee system is working correctly.
"""
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test that all core modules can be imported."""
    print("Testing imports...")

    try:
        from config import Config, get_active_config
        print("[OK] Config module imported successfully")
    except ImportError as e:
        print(f"✗ Config import failed: {e}")
        return False

    try:
        from src.core.orchestrator import Orchestrator
        print("[OK] Orchestrator module imported successfully")
    except ImportError as e:
        print(f"[FAIL] Orchestrator import failed: {e}")
        return False

    try:
        from src.core.watchdog import Watchdog
        print("[OK] Watchdog module imported successfully")
    except ImportError as e:
        print(f"[FAIL] Watchdog import failed: {e}")
        return False

    try:
        from huggingface_integration import HuggingFaceAIEngine
        print("[OK] HuggingFaceAIEngine module imported successfully")
    except ImportError as e:
        print(f"[FAIL] HuggingFaceAIEngine import failed: {e}")
        return False

    try:
        from terminal_ui import TerminalUI
        print("[OK] TerminalUI module imported successfully")
    except ImportError as e:
        print(f"[FAIL] TerminalUI import failed: {e}")
        return False

    return True

def test_configuration():
    """Test configuration loading."""
    print("\nTesting configuration...")

    try:
        from config import get_active_config
        config = get_active_config()
        print(f"[OK] Active AI Implementation: {config['ai_implementation']}")
        print(f"[OK] Vault Path: {config['vault_path']}")
        print(f"[OK] Features: {list(config['features'].keys())}")
        return True
    except Exception as e:
        print(f"[FAIL] Configuration test failed: {e}")
        return False

def test_directories():
    """Test that required directories exist."""
    print("\nTesting directories...")

    required_dirs = [
        'logs',
        'Needs_Action',
        'Pending_Approval',
        'Approved',
        'Done',
        'Scheduled',
        'Briefings',
        'Inbox',
        'Plans'
    ]

    all_exist = True
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"[OK] Directory exists: {directory}")
        else:
            print(f"[FAIL] Directory missing: {directory}")
            all_exist = False

    return all_exist

def main():
    """Run all tests."""
    print("Personal AI Employee System Test")
    print("=" * 40)

    # Run all tests
    imports_ok = test_imports()
    config_ok = test_configuration()
    dirs_ok = test_directories()

    print("\n" + "=" * 40)
    if imports_ok and config_ok and dirs_ok:
        print("[OK] All tests passed! System is ready.")
        return True
    else:
        print("[FAIL] Some tests failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)