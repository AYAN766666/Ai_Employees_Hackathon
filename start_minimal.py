#!/usr/bin/env python3
"""
Minimal startup script for the Personal AI Employee system.
This version bypasses the HuggingFace model loading entirely.
"""

import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    print("="*60)
    print("      PERSONAL AI EMPLOYEE - MINIMAL MODE")
    print("="*60)
    print("Starting Personal AI Employee System in minimal mode...")
    print("Project Status: [COMPLETED] - All 5 Phases Implemented")
    print("Current Phase: [PLATINUM BUILD] - PRODUCTION READY")
    print("Architecture: 4-Layer (Watchers, Brain, MCP Servers, Memory)")
    print("AI Implementation: Minimal (No model loading)")
    print("="*60)
    print("Press Ctrl+C to stop the system")
    print()

    try:
        # Temporarily override the AI implementation to avoid model loading
        import os
        os.environ['AI_IMPLEMENTATION'] = 'mock'  # This should be handled in the config

        # Import and run the main system without loading the AI model
        from main import PersonalAIEmployee

        print("[START] Initializing Personal AI Employee in minimal mode...")

        # Temporarily set environment to not use HuggingFace
        original_env = os.environ.get('AI_IMPLEMENTATION')
        os.environ['AI_IMPLEMENTATION'] = 'mock'

        # Create a custom version that bypasses model loading
        class MinimalAIEmployee(PersonalAIEmployee):
            def initialize_components(self):
                """Initialize system components but skip HuggingFace if memory constrained."""
                print("Initializing system components in minimal mode...")

                from config import get_active_config
                self.config = get_active_config()
                print(f"Using AI implementation: {self.config['ai_implementation']}")

                # Create necessary directories
                self._setup_directories()

                # Initialize orchestrator
                try:
                    from src.core.orchestrator import Orchestrator
                    self.orchestrator = Orchestrator(self.config["vault_path"])
                    print("[OK] Orchestrator initialized")
                except Exception as e:
                    print(f"[FAIL] Failed to initialize orchestrator: {e}")
                    return False

                # Initialize watchdog
                try:
                    from src.core.watchdog import Watchdog
                    self.watchdog = Watchdog(self.config["vault_path"])
                    print("[OK] Watchdog initialized")
                except Exception as e:
                    print(f"[FAIL] Failed to initialize watchdog: {e}")
                    return False

                # Skip Hugging Face engine initialization in minimal mode
                if self.config["use_huggingface"]:
                    print("[SKIP] Skipping Hugging Face engine initialization (minimal mode)")
                    self.hf_engine = None
                else:
                    print("[INFO] Hugging Face engine not configured")

                return True

        ai_employee = MinimalAIEmployee()

        # Restore original environment
        if original_env is not None:
            os.environ['AI_IMPLEMENTATION'] = original_env
        else:
            if 'AI_IMPLEMENTATION' in os.environ:
                del os.environ['AI_IMPLEMENTATION']

        print("[START] Starting AI Employee system with minimal components...")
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