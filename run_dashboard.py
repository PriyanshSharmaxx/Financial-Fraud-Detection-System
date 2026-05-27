#!/usr/bin/env python3
"""
Start the Streamlit Dashboard
"""

import subprocess
import sys
import os

if __name__ == "__main__":
    # Change to project directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Run Streamlit
    cmd = ["streamlit", "run", "dashboard/app.py", "--logger.level=info"]
    
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n\nDashboard stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error running dashboard: {e}")
        sys.exit(1)
