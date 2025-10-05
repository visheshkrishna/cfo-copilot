import pandas as pd
import os

# Path constants
FIXTURES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'fixtures')

def load_data():
    """
    Load all CSV files and return as dataframes.
    
    Returns:
        tuple: (actuals, budget, cash, fx) DataFrames
        
    Raises:
        FileNotFoundError: If any required CSV file is missing
        ValueError: If CSV files are empty or missing required columns
    """
    try:
        actuals = pd.read_csv(os.path.join(FIXTURES_DIR, 'actuals.csv'))
        budget = pd.read_csv(os.path.join(FIXTURES_DIR, 'budget.csv'))
        cash = pd.read_csv(os.path.join(FIXTURES_DIR, 'cash.csv'))
        fx = pd.read_csv(os.path.join(FIXTURES_DIR, 'fx.csv'))
    except FileNotFoundError as e:
        raise FileNotFoundError(
            f"Required CSV file not found: {e.filename}. "
            f"Please ensure all CSV files (actuals.csv, budget.csv, cash.csv, fx.csv) "
            f"are in the fixtures/ directory."
        )
    
    # Validate required columns
    required_cols = {
        'actuals': ['month', 'entity', 'account_category', 'amount', 'currency'],
        'budget': ['month', 'entity', 'account_category', 'amount', 'currency'],
        'cash': ['month', 'entity', 'cash_usd'],
        'fx': ['month', 'currency', 'rate_to_usd']
    }
    
    for name, df in [('actuals', actuals), ('budget', budget), ('cash', cash), ('fx', fx)]:
        missing_cols = set(required_cols[name]) - set(df.columns)
        if missing_cols:
            raise ValueError(
                f"{name}.csv missing required columns: {missing_cols}. "
                f"Expected: {required_cols[name]}, Got: {list(df.columns)}"
            )
    
    # Clean empty rows
    actuals = actuals.dropna(subset=['month'])
    budget = budget.dropna(subset=['month'])
    cash = cash.dropna(subset=['month'])
    fx = fx.dropna(subset=['month'])
    
    # Validate data exists
    if len(actuals) == 0:
        raise ValueError("actuals.csv contains no valid data after cleaning")
    if len(budget) == 0:
        raise ValueError("budget.csv contains no valid data after cleaning")
    
    return actuals, budget, cash, fx

def convert_to_usd(df, fx_df):
    """Convert amounts to USD using FX rates"""
    df = df.merge(fx_df, on=['month', 'currency'], how='left')
    df['amount_usd'] = df['amount'] * df['rate_to_usd']
    return df

def get_revenue_vs_budget(month):
    """Get revenue actual vs budget for a specific month in USD"""
    actuals, budget, cash, fx = load_data()
    
    # Filter for revenue only
    actuals_rev = actuals[actuals['account_category'] == 'Revenue']
    budget_rev = budget[budget['account_category'] == 'Revenue']
    
    # Convert to USD
    actuals_rev = convert_to_usd(actuals_rev, fx)
    budget_rev = convert_to_usd(budget_rev, fx)
    
    # Filter by month and aggregate
    actual_total = actuals_rev[actuals_rev['month'] == month]['amount_usd'].sum()
    budget_total = budget_rev[budget_rev['month'] == month]['amount_usd'].sum()
    variance = actual_total - budget_total
    variance_pct = (variance / budget_total * 100) if budget_total > 0 else 0
    
    return {
        'month': month,
        'actual': round(actual_total, 2),
        'budget': round(budget_total, 2),
        'variance': round(variance, 2),
        'variance_pct': round(variance_pct, 2)
    }

def get_gross_margin_trend(num_months=3):
    """Get gross margin % trend for the last N months"""
    actuals, budget, cash, fx = load_data()
    
    # Convert to USD
    actuals = convert_to_usd(actuals, fx)
    
    # Ensure num_months is an integer (Gemini sometimes passes float)
    num_months = int(num_months)
    
    # Get unique months and sort
    months = sorted(actuals['month'].unique())[-num_months:]
    
    results = []
    for month in months:
        month_data = actuals[actuals['month'] == month]
        revenue = month_data[month_data['account_category'] == 'Revenue']['amount_usd'].sum()
        cogs = month_data[month_data['account_category'] == 'COGS']['amount_usd'].sum()
        gross_profit = revenue - cogs
        gross_margin_pct = (gross_profit / revenue * 100) if revenue > 0 else 0
        
        results.append({
            'month': month,
            'gross_margin_pct': round(gross_margin_pct, 2),
            'revenue': round(revenue, 2),
            'cogs': round(cogs, 2)
        })
    
    return results

def get_opex_breakdown(month):
    """Get Opex breakdown by category for a specific month"""
    actuals, budget, cash, fx = load_data()
    
    # Convert to USD
    actuals = convert_to_usd(actuals, fx)
    
    # Filter for Opex categories
    opex_data = actuals[
        (actuals['month'] == month) & 
        (actuals['account_category'].str.startswith('Opex:'))
    ]
    
    # Group by category
    breakdown = opex_data.groupby('account_category')['amount_usd'].sum().reset_index()
    breakdown.columns = ['category', 'amount']
    breakdown['amount'] = breakdown['amount'].round(2)
    
    # Clean category names
    breakdown['category'] = breakdown['category'].str.replace('Opex:', '')
    
    return breakdown.to_dict('records')

def get_ebitda(month):
    """Calculate EBITDA for a specific month (Revenue - COGS - Opex)"""
    actuals, budget, cash, fx = load_data()
    
    # Convert to USD
    actuals = convert_to_usd(actuals, fx)
    
    month_data = actuals[actuals['month'] == month]
    
    revenue = month_data[month_data['account_category'] == 'Revenue']['amount_usd'].sum()
    cogs = month_data[month_data['account_category'] == 'COGS']['amount_usd'].sum()
    opex = month_data[month_data['account_category'].str.startswith('Opex:')]['amount_usd'].sum()
    
    ebitda = revenue - cogs - opex
    ebitda_margin = (ebitda / revenue * 100) if revenue > 0 else 0
    
    return {
        'month': month,
        'revenue': round(revenue, 2),
        'cogs': round(cogs, 2),
        'opex': round(opex, 2),
        'ebitda': round(ebitda, 2),
        'ebitda_margin_pct': round(ebitda_margin, 2)
    }

def get_cash_runway():
    """Calculate cash runway based on last 3 months burn rate"""
    actuals, budget, cash_df, fx = load_data()
    
    # Convert actuals to USD
    actuals = convert_to_usd(actuals, fx)
    
    # Get last 3 months
    months = sorted(actuals['month'].unique())[-3:]
    
    # Calculate monthly net burn for each month
    burns = []
    for month in months:
        month_data = actuals[actuals['month'] == month]
        revenue = month_data[month_data['account_category'] == 'Revenue']['amount_usd'].sum()
        expenses = month_data[month_data['account_category'] != 'Revenue']['amount_usd'].sum()
        net_burn = expenses - revenue
        burns.append(net_burn)
    
    avg_monthly_burn = sum(burns) / len(burns)
    
    # Get current cash (last month)
    current_cash = cash_df.iloc[-1]['cash_usd']
    current_month = cash_df.iloc[-1]['month']
    
    # Calculate runway in months
    runway_months = current_cash / avg_monthly_burn if avg_monthly_burn > 0 else float('inf')
    
    return {
        'current_cash': round(current_cash, 2),
        'current_month': current_month,
        'avg_monthly_burn': round(avg_monthly_burn, 2),
        'runway_months': round(runway_months, 1)
    }