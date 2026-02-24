#!/usr/bin/env python3
"""
Script to start the Personal AI Employee in minimal mode with mock AI implementation.
"""

import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    print("="*60)
    print("      PERSONAL AI EMPLOYEE - MOCK MODE")
    print("="*60)
    print("Starting Personal AI Employee System with mock AI implementation...")
    print("Project Status: [COMPLETED] - All 5 Phases Implemented")
    print("Current Phase: [PLATINUM BUILD] - PRODUCTION READY")
    print("Architecture: 4-Layer (Watchers, Brain, MCP Servers, Memory)")
    print("AI Implementation: Mock (No model loading)")
    print("="*60)
    print("Press Ctrl+C to stop the system")
    print()

    try:
        # Set environment to use mock implementation
        original_ai_impl = os.environ.get('AI_IMPLEMENTATION')
        os.environ['AI_IMPLEMENTATION'] = 'mock'

        # Import and run the main system
        from main import PersonalAIEmployee

        print("[START] Initializing Personal AI Employee with mock implementation...")
        ai_employee = PersonalAIEmployee()

        print("[START] Starting AI Employee system...")
        ai_employee.run()

    except KeyboardInterrupt:
        print("\n[INTERRUPT] System stopped by user.")
    except Exception as e:
        print(f"[ERROR] An error occurred: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        # Restore original environment
        if 'AI_IMPLEMENTATION' in os.environ:
            if original_ai_impl is not None:
                os.environ['AI_IMPLEMENTATION'] = original_ai_impl
            else:
                del os.environ['AI_IMPLEMENTATION']
        print("[EXIT] Personal AI Employee System stopped.")

if __name__ == "__main__":
    main()