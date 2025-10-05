"""
Integration tests for the CFO Copilot
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
from agent.tools import load_data, convert_to_usd

def test_load_data():
    """Test that all CSV files load correctly"""
    actuals, budget, cash, fx = load_data()
    
    # Check all dataframes loaded
    assert isinstance(actuals, pd.DataFrame)
    assert isinstance(budget, pd.DataFrame)
    assert isinstance(cash, pd.DataFrame)
    assert isinstance(fx, pd.DataFrame)
    
    # Check they have data
    assert len(actuals) > 0
    assert len(budget) > 0
    assert len(cash) > 0
    assert len(fx) > 0
    
    # Check required columns exist
    assert 'month' in actuals.columns
    assert 'entity' in actuals.columns
    assert 'account_category' in actuals.columns
    assert 'amount' in actuals.columns
    assert 'currency' in actuals.columns
    
    print(f"✅ Data loading test passed: {len(actuals)} actual records")

def test_convert_to_usd():
    """Test USD conversion functionality"""
    actuals, budget, cash, fx = load_data()
    
    # Convert actuals to USD
    actuals_usd = convert_to_usd(actuals, fx)
    
    # Check new column exists
    assert 'amount_usd' in actuals_usd.columns
    
    # Check USD amounts are calculated
    assert actuals_usd['amount_usd'].notna().all()
    assert (actuals_usd['amount_usd'] > 0).all()
    
    # Check USD amounts match for USD currency
    usd_rows = actuals_usd[actuals_usd['currency'] == 'USD']
    if len(usd_rows) > 0:
        # For USD, amount_usd should equal amount
        assert (usd_rows['amount_usd'] == usd_rows['amount']).all()
    
    print(f"✅ USD conversion test passed: {len(actuals_usd)} records converted")

def test_data_integrity():
    """Test data integrity and consistency"""
    actuals, budget, cash, fx = load_data()
    
    # Check months are in correct format
    assert actuals['month'].str.match(r'\d{4}-\d{2}').all()
    
    # Check no negative amounts (except for specific cases)
    assert (actuals['amount'] >= 0).all()
    
    # Check account categories are valid
    valid_categories = ['Revenue', 'COGS', 'Opex:Marketing', 'Opex:Sales', 'Opex:R&D', 'Opex:Admin']
    assert actuals['account_category'].isin(valid_categories).all()
    
    # Check entities are valid
    valid_entities = ['ParentCo', 'EMEA']
    assert actuals['entity'].isin(valid_entities).all()
    
    print(f"✅ Data integrity test passed")

if __name__ == "__main__":
    # Run tests manually
    print("Running integration tests...\n")
    test_load_data()
    test_convert_to_usd()
    test_data_integrity()
    print("\n🎉 All integration tests passed!")