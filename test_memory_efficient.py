#!/usr/bin/env python3
"""
Test script to verify the Personal AI Employee can be imported and initialized.
"""

import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_basic_import():
    """Test basic import of the main module."""
    try:
        print("Testing basic import...")
        from main_memory_efficient import PersonalAIEmployee
        print("[SUCCESS] Successfully imported PersonalAIEmployee")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to import PersonalAIEmployee: {e}")
        return False

def test_initialization():
    """Test initializing the Personal AI Employee with memory efficient mode."""
    try:
        print("Testing initialization with memory efficient mode...")
        from main_memory_efficient import PersonalAIEmployee
        ai_employee = PersonalAIEmployee(memory_efficient=True)
        print("[SUCCESS] Successfully initialized PersonalAIEmployee with memory efficient mode")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to initialize PersonalAIEmployee: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("="*60)
    print("PERSONAL AI EMPLOYEE - MEMORY EFFICIENT TEST")
    print("="*60)

    success_count = 0
    total_tests = 2

    if test_basic_import():
        success_count += 1

    print()

    if test_initialization():
        success_count += 1

    print()
    print("="*60)
    print(f"Test Results: {success_count}/{total_tests} tests passed")
    print("="*60)

    if success_count == total_tests:
        print("[OVERALL SUCCESS] System can run in memory-efficient mode")
        return 0
    else:
        print("[OVERALL FAILURE] System has issues running in memory-efficient mode")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)