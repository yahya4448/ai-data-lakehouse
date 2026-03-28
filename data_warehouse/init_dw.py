#!/usr/bin/env python
"""
Initialize the Data Warehouse
"""

import sys
from pathlib import Path

# Add paths
sys.path.insert(0, str(Path(__file__).resolve().parent))

from models.initialize import DataWarehouseInitializer

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🗂️  INITIALIZING DATA WAREHOUSE SCHEMAS")
    print("="*60 + "\n")
    
    initializer = DataWarehouseInitializer()
    initializer.initialize()
    
    print("\n" + "="*60)
    print("✅ INITIALIZATION COMPLETE")
    print("="*60 + "\n")
