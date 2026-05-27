#!/usr/bin/env python3
"""
Start the FastAPI Backend Server
"""

import subprocess
import sys
import os

if __name__ == "__main__":
    # Change to project directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Run Uvicorn
    cmd = [
        "uvicorn",
        "api.main:app",
        "--host", "0.0.0.0",
        "--port", "8000",
        "--reload"
    ]
    
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n\nAPI server stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error running API server: {e}")
        sys.exit(1)
