"""
Simple test script to verify the financial data application works.
This script tests the basic functionality without making actual API calls.
"""

import sys
import os

def test_imports():
    """Test if all required modules can be imported."""
    print("Testing imports...")
    
    try:
        import pandas as pd
        print("[OK] pandas imported successfully")
    except ImportError as e:
        print(f"[FAIL] pandas import failed: {e}")
        return False
    
    try:
        import numpy as np
        print("[OK] numpy imported successfully")
    except ImportError as e:
        print(f"[FAIL] numpy import failed: {e}")
        return False
    
    try:
        import yfinance as yf
        print("[OK] yfinance imported successfully")
    except ImportError as e:
        print(f"[FAIL] yfinance import failed: {e}")
        return False
    
    try:
        import boto3
        print("[OK] boto3 imported successfully")
    except ImportError as e:
        print(f"[FAIL] boto3 import failed: {e}")
        return False
    
    return True

def test_application_structure():
    """Test if the application files are properly structured."""
    print("\nTesting application structure...")
    
    required_files = [
        "financial_data_app.py",
        "config.py",
        "requirements.txt",
        "README.md"
    ]
    
    missing_files = []
    for file in required_files:
        if os.path.exists(file):
            print(f"[OK] {file} exists")
        else:
            print(f"[MISS] {file} missing")
            missing_files.append(file)
    
    return len(missing_files) == 0

def test_basic_functionality():
    """Test basic functionality without API calls."""
    print("\nTesting basic functionality...")
    
    try:
        # Test if the main module can be imported
        sys.path.insert(0, '.')
        from financial_data_app import FinancialDataRetriever
        print("[OK] FinancialDataRetriever class imported successfully")
        
        # Test if the class can be instantiated
        retriever = FinancialDataRetriever()
        print("[OK] FinancialDataRetriever instantiated successfully")
        
        # Test configuration import
        import config
        print("[OK] Configuration module imported successfully")
        
        # Test configuration functions
        tickers = config.get_tickers_by_sector("tech")
        print(f"[OK] Configuration function works: {len(tickers)} tech tickers loaded")
        
        return True
        
    except Exception as e:
        print(f"[FAIL] Basic functionality test failed: {e}")
        return False

def test_data_validation():
    """Test data validation functions."""
    print("\nTesting data validation...")
    
    try:
        import config
        
        # Test ticker validation
        valid_ticker = config.validate_ticker("HUBS")
        invalid_ticker = config.validate_ticker("INVALID123")
        
        if valid_ticker and not invalid_ticker:
            print("[OK] Ticker validation works correctly")
        else:
            print("[FAIL] Ticker validation failed")
            return False
        
        # Test filename generation
        filename = config.get_export_filename()
        if filename and filename.endswith('.csv'):
            print(f"[OK] Filename generation works: {filename}")
        else:
            print("[FAIL] Filename generation failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"[FAIL] Data validation test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=== Financial Data Application Test Suite ===\n")
    
    tests = [
        ("Import Test", test_imports),
        ("Structure Test", test_application_structure),
        ("Functionality Test", test_basic_functionality),
        ("Validation Test", test_data_validation)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        print(f"Running {test_name}...")
        try:
            if test_func():
                print(f"[PASS] {test_name}\n")
                passed += 1
            else:
                print(f"[FAIL] {test_name}\n")
                failed += 1
        except Exception as e:
            print(f"[ERROR] {test_name}: {e}\n")
            failed += 1
    
    print("=== Test Results ===")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total: {passed + failed}")
    
    if failed == 0:
        print("\nAll tests passed! The application is ready to use.")
        print("\nTo run the full application with real data:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run the application: python financial_data_app.py")
    else:
        print(f"\n{failed} test(s) failed. Please check the errors above.")
        print("You may need to install missing dependencies:")
        print("pip install -r requirements.txt")

if __name__ == "__main__":
    main() 