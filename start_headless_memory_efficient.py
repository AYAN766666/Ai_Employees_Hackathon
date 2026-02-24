#!/usr/bin/env python3
"""
Script to start the Personal AI Employee in headless mode with memory-efficient model.
"""

import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    print("="*60)
    print("      PERSONAL AI EMPLOYEE - HEADLESS MODE (MEMORY EFFICIENT)")
    print("="*60)
    print("Starting Personal AI Employee System...")
    print("Project Status: [COMPLETED] - All 5 Phases Implemented")
    print("Current Phase: [PLATINUM BUILD] - PRODUCTION READY")
    print("Architecture: 4-Layer (Watchers, Brain, MCP Servers, Memory)")
    print("AI Implementation: Memory Efficient (Using smaller model)")
    print("="*60)
    print("Press Ctrl+C to stop the system")
    print()

    try:
        # Import and run the main system with memory-efficient settings
        print("[START] Initializing Personal AI Employee with memory-efficient settings...")

        # Set environment variables to limit memory usage before importing
        os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'max_split_size_mb:128'

        # Import the main module
        from main import PersonalAIEmployee

        print("[START] Starting AI Employee system...")
        ai_employee = PersonalAIEmployee(memory_efficient=True)
        ai_employee.run()

    except KeyboardInterrupt:
        print("\n[INTERRUPT] System stopped by user.")
    except Exception as e:
        print(f"[ERROR] An error occurred: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        print("[EXIT] Personal AI Employee System stopped.")

if __name__ == "__main__":
    main()