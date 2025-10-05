# CFO Copilot - FP&A Agent

An AI-powered financial analysis assistant that answers CFO questions from CSV data with automatic chart generation using Google Gemini AI.

## 🚀 Features

- 💬 **Natural Language Interface** - Ask questions in plain English
- 📊 **Automatic Visualizations** - Interactive Plotly charts generated automatically
- 💰 **Multi-Currency Support** - Handles USD and EUR with automatic conversion
- 🤖 **AI-Powered** - Uses Google Gemini 2.0 Flash with function calling
- ⚡ **Performance Optimized** - Query caching for fast responses
- 🧪 **Well Tested** - Comprehensive test suite with pytest

## 📋 Prerequisites

- **Python 3.9+**
- **Google Gemini API key** - [Get a free key here](https://aistudio.google.com/app/apikey)

## 🔧 Installation

### 1. Clone or Download the Project

```bash
cd "finn ai"
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your Gemini API key
# GEMINI_API_KEY=your_actual_api_key_here
```

## ▶️ Running the Application

```bash
streamlit run app.py
```

The app will automatically open in your browser at `http://localhost:8501`

## 🧪 Running Tests

```bash
# Run all tests with verbose output
pytest tests/ -v

# Run specific test file
pytest tests/test_tools.py -v

# Run with coverage report
pytest tests/ --cov=agent --cov-report=html

# Run tests with print statements visible
pytest tests/ -v -s
```

Expected output:
```
============================= test session starts ==============================
collected 8 items

tests/test_integration.py::test_load_data PASSED
tests/test_integration.py::test_convert_to_usd PASSED
tests/test_integration.py::test_data_integrity PASSED
tests/test_tools.py::test_get_revenue_vs_budget PASSED
tests/test_tools.py::test_get_gross_margin_trend PASSED
tests/test_tools.py::test_get_opex_breakdown PASSED
tests/test_tools.py::test_get_ebitda PASSED
tests/test_tools.py::test_get_cash_runway PASSED

============================== 8 passed in 2.34s ================================
```

## 💬 Example Questions

### Revenue Analysis
```
"What was June 2025 revenue vs budget?"
"Show me revenue for Q2 2025"
"How did we perform against budget in June?"
```

### Gross Margin Analysis
```
"Show me gross margin trend for last 3 months"
"What's the gross margin for June 2025?"
"How has our margin changed over time?"
```

### Operating Expenses
```
"Break down Opex by category for June 2025"
"What were our operating expenses last month?"
"Show me Marketing spend for June"
```

### Profitability (EBITDA)
```
"What is our EBITDA for June 2025?"
"Show me EBITDA margin"
"What's our profitability this month?"
```

### Cash Management
```
"What is our cash runway right now?"
"How many months of cash do we have left?"
"What's our burn rate?"
```

## 📁 Project Structure

```
finn-ai/
├── app.py                      # Streamlit UI entry point
│
├── agent/                      # Core agent logic
│   ├── __init__.py            # Package initializer
│   ├── planner.py             # Gemini function calling & routing
│   └── tools.py               # Data processing & calculations
│
├── fixtures/                   # Sample financial data
│   ├── actuals.csv            # Monthly actuals (2023-2025)
│   ├── budget.csv             # Monthly budget (2023-2025)
│   ├── fx.csv                 # Currency exchange rates
│   └── cash.csv               # Monthly cash balances
│
├── tests/                      # Test suite
│   ├── test_tools.py          # Unit tests for data functions
│   └── test_integration.py    # Integration tests
│
├── requirements.txt            # Python dependencies
├── .env.example               # Environment template
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## 🏗️ Architecture

The application follows a clean layered architecture:

```
┌─────────────────────────────────────┐
│          User Interface             │
│        (Streamlit Chat UI)          │
└───────────────┬─────────────────────┘
                │
                │ User Query
                ▼
┌─────────────────────────────────────┐
│         Agent Planner               │
│   (Gemini Function Calling API)     │
│   • Intent Classification           │
│   • Function Selection              │
└───────────────┬─────────────────────┘
                │
                │ Function Call
                ▼
┌─────────────────────────────────────┐
│         Data Tools                  │
│      (Pandas Processing)            │
│   • Load & Clean Data               │
│   • Currency Conversion             │
│   • Metric Calculations             │
└───────────────┬─────────────────────┘
                │
                │ Structured Data
                ▼
┌─────────────────────────────────────┐
│       Visualization                 │
│      (Plotly Charts)                │
│   • Bar Charts (Revenue vs Budget)  │
│   • Line Charts (Trends)            │
│   • Pie Charts (Opex Breakdown)     │
│   • Metrics (KPIs)                  │
└─────────────────────────────────────┘
```

### Component Details

**1. Streamlit UI (`app.py`)**
- Chat interface with message history
- Loading indicators during processing
- Error handling and display
- Chart rendering with Plotly

**2. Agent Planner (`agent/planner.py`)**
- Uses Gemini 2.0 Flash for intent understanding
- Function calling to map questions to tools
- Natural language response generation

**3. Data Tools (`agent/tools.py`)**
- `load_data()` - Loads and validates CSV files
- `convert_to_usd()` - Currency conversion
- `get_revenue_vs_budget()` - Revenue metrics
- `get_gross_margin_trend()` - Margin analysis
- `get_opex_breakdown()` - Operating expenses
- `get_ebitda()` - Profitability metrics
- `get_cash_runway()` - Cash management

## 📊 Data Format

### Input CSV Files

**actuals.csv / budget.csv**
```csv
month,entity,account_category,amount,currency
2025-06,ParentCo,Revenue,780000,USD
2025-06,ParentCo,COGS,117000,USD
2025-06,ParentCo,Opex:Marketing,156000,USD
2025-06,EMEA,Revenue,212000,EUR
```

**fx.csv**
```csv
month,currency,rate_to_usd
2025-06,USD,1
2025-06,EUR,1.108
```

**cash.csv**
```csv
month,entity,cash_usd
2025-06,Consolidated,4335000
```

### Account Categories

- **Revenue** - Top-line sales
- **COGS** - Cost of Goods Sold
- **Opex:Marketing** - Marketing expenses
- **Opex:Sales** - Sales expenses
- **Opex:R&D** - Research & Development
- **Opex:Admin** - Administrative expenses

## 📈 Metrics & Calculations

| Metric | Formula | Description |
|--------|---------|-------------|
| **Revenue** | `SUM(Revenue category in USD)` | Total revenue converted to USD using FX rates |
| **Gross Margin %** | `(Revenue - COGS) / Revenue × 100` | Percentage of revenue retained after COGS |
| **Opex** | `SUM(Opex:* categories in USD)` | Total operating expenses by category |
| **EBITDA** | `Revenue - COGS - Opex` | Earnings before interest, tax, depreciation & amortization (simplified) |
| **EBITDA Margin %** | `EBITDA / Revenue × 100` | EBITDA as percentage of revenue |
| **Variance** | `Actual - Budget` | Difference between actual and budgeted amounts |
| **Variance %** | `(Actual - Budget) / Budget × 100` | Variance as percentage of budget |
| **Cash Runway** | `Current Cash / Avg Monthly Burn` | Months of cash remaining (based on last 3 months) |
| **Monthly Burn** | `AVG(Expenses - Revenue)` over last 3 months | Average monthly cash consumption |

## 🔧 Technical Stack

- **Language**: Python 3.9+
- **UI Framework**: Streamlit 1.x
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly
- **AI/LLM**: Google Generative AI (Gemini 2.0 Flash)
- **Testing**: Pytest
- **Environment**: python-dotenv

## 📝 Key Assumptions

1. **Date Format**: All dates in `YYYY-MM` format (e.g., `2025-06`)
2. **Currencies**: Base currency is USD, EUR converted using FX rates
3. **Data Range**: January 2023 - December 2025 (3 years)
4. **Entities**: 
   - `ParentCo` - Reports in USD
   - `EMEA` - Reports in EUR
5. **EBITDA Calculation**: Simplified without Depreciation & Amortization
6. **Cash Runway**: Calculated using last 3 months average burn rate
7. **FX Conversion**: Monthly rates applied via left join on month + currency

## ⚠️ Error Handling

The application includes comprehensive error handling:

- **File Not Found**: Clear message indicating which CSV is missing
- **Missing Columns**: Lists expected vs actual columns
- **Empty Data**: Detects empty CSVs after cleaning
- **Invalid Dates**: Handles queries for dates outside data range
- **Currency Errors**: Manages missing FX rates gracefully
- **Division by Zero**: Protects margin calculations when revenue = 0
- **API Failures**: Catches and displays Gemini API errors

## 🚧 Known Limitations

1. **Static Data**: CSV files must be manually updated (no database)
2. **Single User**: Not designed for concurrent users
3. **Historical Only**: No forecasting or predictive analytics
4. **Limited Currencies**: Only USD and EUR supported
5. **No Authentication**: Open access (suitable for demo only)
6. **Simplified EBITDA**: Does not include D&A adjustments

## 🎯 Future Enhancements

Potential improvements for production use:

- [ ] Database integration (PostgreSQL, BigQuery)
- [ ] PDF export for board presentations
- [ ] Waterfall charts for variance analysis
- [ ] Support for additional currencies (GBP, JPY, etc.)
- [ ] User authentication and authorization
- [ ] Data upload interface (drag & drop CSV)
- [ ] Time-series forecasting
- [ ] Budget vs forecast vs actual comparison
- [ ] Drill-down capabilities (entity-level details)
- [ ] Export to Excel functionality

## 🤝 Contributing

This is a demonstration project. For improvements:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

MIT License - Feel free to use and modify

## 👤 Author

Built as part of the FP&A Coding Assignment

---

**Questions or Issues?** Check that:
- Your `.env` file has a valid `GEMINI_API_KEY`
- All CSV files are in the `fixtures/` directory
- You're running Python 3.9 or higher
- Virtual environment is activated
