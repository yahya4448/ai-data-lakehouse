"""
Master Pipeline Orchestrator
Coordinates Bronze → Silver → Gold transformations
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from models.initialize import DataWarehouseInitializer
from models.bronze.extract import BronzeExtractor
from models.silver.transform import StarSchemaBuilder


class PipelineOrchestrator:
    def __init__(self):
        self.initializer = DataWarehouseInitializer()
        self.bronze_extractor = BronzeExtractor()
        self.schema_builder = StarSchemaBuilder()

    def run_full_pipeline(self):
        """Execute complete ETL pipeline"""
        print("\n")
        print("╔" + "=" * 58 + "╗")
        print("║" + " " * 15 + "🚀 DATA LAKEHOUSE PIPELINE 🚀" + " " * 13 + "║")
        print("╚" + "=" * 58 + "╝")

        try:
            # Step 1: Initialize
            print("\n[1/3] Initialize Data Warehouse...")
            self.initializer.initialize()

            # Step 2: Bronze extraction
            print("\n[2/3] Extract Bronze Layer...")
            self.bronze_extractor.run()

            # Step 3: Silver & Gold transformation
            print("\n[3/3] Transform Silver & Gold Layers...")
            self.schema_builder.run()

            print("\n")
            print("╔" + "=" * 58 + "╗")
            print("║" + " " * 10 + "✅ PIPELINE COMPLETED SUCCESSFULLY! ✅" + " " * 10 + "║")
            print("╚" + "=" * 58 + "╝")
            print("\n📊 Your data lakehouse is ready for analysis!")
            print("   Next: Configure your AI Agent to query the Gold layer.\n")

        except Exception as e:
            print("\n")
            print("╔" + "=" * 58 + "╗")
            print("║" + " " * 15 + "❌ PIPELINE FAILED ❌" + " " * 20 + "║")
            print("╚" + "=" * 58 + "╝")
            print(f"\nError: {str(e)}\n")
            raise


def main():
    orchestrator = PipelineOrchestrator()
    orchestrator.run_full_pipeline()


if __name__ == "__main__":
    main()
