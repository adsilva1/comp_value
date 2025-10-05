"""
Configuration file for the Financial Data Application

This file contains customizable settings for the financial data retrieval application.
Users can modify these settings to customize the application behavior.
"""

# Default stock tickers for analysis
DEFAULT_TICKERS = [
    "AAPL",   # Apple Inc.
    "MSFT",   # Microsoft Corporation
    "GOOGL",  # Alphabet Inc. (Google)
    "AMZN",   # Amazon.com Inc.
    "TSLA",   # Tesla Inc.
    "META",   # Meta Platforms Inc. (Facebook)
    "NVDA",   # NVIDIA Corporation
    "JPM",    # JPMorgan Chase & Co.
    "JNJ",    # Johnson & Johnson
    "V"       # Visa Inc.
]

# Additional ticker lists for different sectors
TECH_TICKERS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "NFLX", "ADBE", "CRM"
]

FINANCE_TICKERS = [
    "JPM", "BAC", "WFC", "GS", "MS", "C", "USB", "PNC", "TFC", "COF"
]

HEALTHCARE_TICKERS = [
    "JNJ", "UNH", "PFE", "ABT", "TMO", "MDT", "ABBV", "BMY", "LLY", "MRK"
]

ENERGY_TICKERS = [
    "XOM", "CVX", "COP", "EOG", "SLB", "MPC", "PSX", "VLO", "HES", "DVN"
]

# Data quality settings
DATA_QUALITY_SETTINGS = {
    "min_quarters_required": 2,      # Minimum quarters of data required for TTM calculation
    "max_ebit_margin": 0.5,          # Maximum reasonable EBIT margin (50%)
    "min_ebit_margin": -0.5,         # Minimum reasonable EBIT margin (-50%)
    "allow_negative_revenue": False,  # Whether to allow negative revenue
    "require_interest_expense": False # Whether interest expense is required
}

# Export settings
EXPORT_SETTINGS = {
    "default_filename_format": "ttm_financial_data_{date}.csv",
    "date_format": "%Y%m%d",
    "include_timestamp": True,
    "decimal_places": 2
}

# AWS S3 settings (optional)
AWS_SETTINGS = {
    "default_bucket": "financial-data-bucket",
    "default_prefix": "ttm-analysis/",
    "region": "us-east-1",
    "profile_name": None  # Set to your AWS profile name if needed
}

# Logging configuration
LOGGING_CONFIG = {
    "level": "INFO",  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file_output": False,
    "log_filename": "financial_data_app.log"
}

# API settings
API_SETTINGS = {
    "request_timeout": 30,       # Timeout in seconds for API requests
    "max_retries": 3,           # Maximum retry attempts for failed requests
    "retry_delay": 1.0,         # Delay between retries in seconds
    "rate_limit_delay": 0.1     # Delay between API calls to avoid rate limiting
}

# Field name mappings for yfinance data
# These are alternative field names that the application will try if the primary field is not found
FIELD_MAPPINGS = {
    "revenue": [
        "Total Revenue",
        "Revenue", 
        "Net Sales",
        "Total Revenues",
        "Operating Revenue",
        "Net Revenue",
        "Sales"
    ],
    "ebit": [
        "EBIT",
        "Operating Income",
        "Operating Income Loss",
        "Income From Operations",
        "Operating Earnings",
        "Operating Profit"
    ],
    "interest_expense": [
        "Interest Expense",
        "Interest Expense Non Operating",
        "Interest Income Expense Net",
        "Net Interest Expense",
        "Interest Paid",
        "Interest Expense Net",
        "Interest Cost"
    ],
    "net_income": [
        "Net Income",
        "Net Income Common Stockholders",
        "Net Income Applicable To Common Shares",
        "Net Earnings"
    ],
    "tax_expense": [
        "Tax Provision",
        "Income Tax Expense",
        "Provision For Income Taxes",
        "Tax Expense"
    ],
    "stockholders_equity": [
        "Total Stockholder Equity",
        "Stockholders Equity",
        "Total Shareholders Equity",
        "Shareholders Equity",
        "Total Equity",
        "Stockholders' Equity",
        "Total Stockholders' Equity",
        "Common Stockholders Equity",
        "Total Common Stockholders Equity"
    ],
    "minority_interest": [
        "Minority Interest",
        "Non Controlling Interest",
        "Noncontrolling Interest",
        "Non-Controlling Interest",
        "Minority Shareholders Equity",
        "Non Controlling Interest In Consolidated Entity"
    ]
}

# Validation rules for financial metrics
VALIDATION_RULES = {
    "revenue_growth_limit": 10.0,    # Maximum reasonable quarterly revenue growth (10x)
    "ebit_volatility_limit": 5.0,    # Maximum EBIT volatility ratio
    "interest_coverage_min": 0.0,    # Minimum interest coverage ratio
    "data_completeness_min": 0.5     # Minimum data completeness ratio (50%)
}

# Display settings
DISPLAY_SETTINGS = {
    "currency_format": "${:,.0f}",
    "percentage_format": "{:.2%}",
    "large_number_format": "{:,.0f}",
    "show_warnings": True,
    "max_display_companies": 20
}

# Custom analysis settings
ANALYSIS_SETTINGS = {
    "calculate_ratios": True,        # Whether to calculate financial ratios
    "include_growth_rates": True,    # Whether to include growth rate calculations
    "benchmark_against_sector": False, # Whether to include sector benchmarking
    "include_peer_comparison": False   # Whether to include peer comparison
}

def get_tickers_by_sector(sector: str) -> list:
    """
    Get ticker list for a specific sector.
    
    Args:
        sector: Sector name ('tech', 'finance', 'healthcare', 'energy', 'default')
    
    Returns:
        List of ticker symbols for the specified sector
    """
    sector_map = {
        'tech': TECH_TICKERS,
        'finance': FINANCE_TICKERS,
        'healthcare': HEALTHCARE_TICKERS,
        'energy': ENERGY_TICKERS,
        'default': DEFAULT_TICKERS
    }
    
    return sector_map.get(sector.lower(), DEFAULT_TICKERS)

def get_export_filename(base_name: str = "ttm_financial_data") -> str:
    """
    Generate export filename with timestamp.
    
    Args:
        base_name: Base filename without extension
    
    Returns:
        Formatted filename with timestamp
    """
    from datetime import datetime
    
    date_str = datetime.now().strftime(EXPORT_SETTINGS["date_format"])
    return f"{base_name}_{date_str}.csv"

def validate_ticker(ticker: str) -> bool:
    """
    Validate if a ticker symbol is properly formatted.
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        True if ticker is valid format, False otherwise
    """
    if not ticker or not isinstance(ticker, str):
        return False
    
    # Basic validation: 1-5 characters, alphanumeric, uppercase
    ticker = ticker.upper().strip()
    return len(ticker) >= 1 and len(ticker) <= 5 and ticker.isalnum()

# Example usage configurations
EXAMPLE_CONFIGS = {
    "basic_analysis": {
        "tickers": ["AAPL", "MSFT", "GOOGL"],
        "export_csv": True,
        "upload_s3": False
    },
    "sector_analysis": {
        "tickers": TECH_TICKERS,
        "export_csv": True,
        "upload_s3": True,
        "s3_bucket": "financial-analysis",
        "s3_key": "sector-analysis/tech_companies.csv"
    },
    "comprehensive_analysis": {
        "tickers": DEFAULT_TICKERS,
        "export_csv": True,
        "upload_s3": True,
        "include_ratios": True,
        "include_growth": True
    }
} 