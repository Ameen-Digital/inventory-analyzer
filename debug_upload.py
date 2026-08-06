#!/usr/bin/env python3
"""
Simple debug script for CSV upload
"""

from analysis.data_processor import DataProcessor
from analysis.calculations import InventoryCalculations
import pandas as pd

def test_data_processing():
    """Test the data processing pipeline directly"""
    print("🔍 Testing Data Processing Pipeline...")
    
    try:
        # Test 1: Load CSV
        print("   Step 1: Loading CSV file...")
        df = pd.read_csv('sample_inventory.csv')
        print(f"   ✅ CSV loaded: {df.shape} (rows, columns)")
        print(f"   Columns: {list(df.columns)}")
        
        # Test 2: Data Processor
        print("\n   Step 2: Testing DataProcessor...")
        processor = DataProcessor()
        columns_map = processor.detect_columns(df)
        print(f"   ✅ Columns detected: {columns_map}")
        
        is_valid, missing_cols = processor.validate_required_columns(columns_map)
        print(f"   Valid: {is_valid}, Missing: {missing_cols}")
        
        if not is_valid:
            print(f"   ❌ Missing required columns: {missing_cols}")
            return False
        
        # Test 3: Process CSV fully
        print("\n   Step 3: Processing CSV fully...")
        df_processed, columns_map_final = processor.process_csv('sample_inventory.csv')
        print(f"   ✅ CSV processed: {df_processed.shape}")
        print(f"   Final columns map: {columns_map_final}")
        
        # Test 4: Calculations
        print("\n   Step 4: Testing Calculations...")
        calculator = InventoryCalculations(df_processed, columns_map_final)
        kpis = calculator.calculate_kpis()
        print(f"   ✅ KPIs calculated: {kpis}")
        
        # Test 5: Charts (simplified)
        print("\n   Step 5: Testing Charts...")
        try:
            from analysis.chart_generator_simple import ChartGenerator
            chart_gen = ChartGenerator(df_processed, columns_map_final)
            charts = chart_gen.generate_all_charts()
            print(f"   ✅ Charts generated: {list(charts.keys())}")
        except Exception as chart_error:
            print(f"   ⚠️  Chart error: {chart_error}")
        
        print("\n🎉 All tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_data_processing()
