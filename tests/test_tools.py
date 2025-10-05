"""
Tests for agent/tools.py data functions
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agent.tools import (
    get_revenue_vs_budget,
    get_gross_margin_trend,
    get_opex_breakdown,
    get_ebitda,
    get_cash_runway
)

def test_get_revenue_vs_budget():
    """Test revenue vs budget calculation for a known month"""
    result = get_revenue_vs_budget('2025-06')
    
    # Check structure
    assert 'month' in result
    assert 'actual' in result
    assert 'budget' in result
    assert 'variance' in result
    assert 'variance_pct' in result
    
    # Check types
    assert isinstance(result['actual'], float)
    assert isinstance(result['budget'], float)
    assert result['month'] == '2025-06'
    
    # Check values are reasonable (positive revenue)
    assert result['actual'] > 0
    assert result['budget'] > 0
    
    print(f"✅ Revenue test passed: {result}")

def test_get_gross_margin_trend():
    """Test gross margin trend calculation"""
    result = get_gross_margin_trend(3)
    
    # Check it returns a list
    assert isinstance(result, list)
    assert len(result) == 3
    
    # Check first item structure
    first_item = result[0]
    assert 'month' in first_item
    assert 'gross_margin_pct' in first_item
    assert 'revenue' in first_item
    assert 'cogs' in first_item
    
    # Check gross margin is reasonable (0-100%)
    for item in result:
        assert 0 <= item['gross_margin_pct'] <= 100
        assert item['revenue'] > 0
    
    print(f"✅ Gross margin test passed: {len(result)} months")

def test_get_opex_breakdown():
    """Test Opex breakdown by category"""
    result = get_opex_breakdown('2025-06')
    
    # Check it returns a list
    assert isinstance(result, list)
    assert len(result) > 0
    
    # Check structure of first item
    if result:
        first_item = result[0]
        assert 'category' in first_item
        assert 'amount' in first_item
        
    # Check categories exist (Marketing, Sales, etc.)
    categories = [item['category'] for item in result]
    assert len(categories) > 0
    
    # Check all amounts are positive
    for item in result:
        assert item['amount'] > 0
    
    print(f"✅ Opex breakdown test passed: {len(result)} categories")

def test_get_ebitda():
    """Test EBITDA calculation"""
    result = get_ebitda('2025-06')
    
    # Check structure
    assert 'month' in result
    assert 'revenue' in result
    assert 'cogs' in result
    assert 'opex' in result
    assert 'ebitda' in result
    assert 'ebitda_margin_pct' in result
    
    # Check calculation logic: EBITDA = Revenue - COGS - Opex
    calculated_ebitda = result['revenue'] - result['cogs'] - result['opex']
    assert abs(result['ebitda'] - calculated_ebitda) < 0.01  # Allow small rounding difference
    
    # Check values are reasonable
    assert result['revenue'] > 0
    assert result['cogs'] > 0
    assert result['opex'] > 0
    
    print(f"✅ EBITDA test passed: ${result['ebitda']:,.2f}")

def test_get_cash_runway():
    """Test cash runway calculation"""
    result = get_cash_runway()
    
    # Check structure
    assert 'current_cash' in result
    assert 'current_month' in result
    assert 'avg_monthly_burn' in result
    assert 'runway_months' in result
    
    # Check types
    assert isinstance(result['current_cash'], float)
    assert isinstance(result['avg_monthly_burn'], float)
    assert isinstance(result['runway_months'], float)
    
    # Check values are reasonable
    assert result['current_cash'] > 0
    assert result['runway_months'] > 0
    
    print(f"✅ Cash runway test passed: {result['runway_months']} months")

if __name__ == "__main__":
    # Run tests manually
    print("Running tests...\n")
    test_get_revenue_vs_budget()
    test_get_gross_margin_trend()
    test_get_opex_breakdown()
    test_get_ebitda()
    test_get_cash_runway()
    print("\n🎉 All tests passed!")