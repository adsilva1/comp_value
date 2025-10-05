# Installation Guide

## Quick Setup

1. **Navigate to the application directory:**
   ```bash
   cd comp_values
   ```

2. **Install required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python financial_data_app.py
   ```

## Manual Package Installation

If you prefer to install packages individually:

```bash
pip install pandas numpy yfinance boto3
```

## Test Installation

To verify everything is working:

```bash
python test_app.py
```

## Usage Examples

### Basic Usage
```python
from financial_data_app import FinancialDataRetriever

# Create retriever instance
retriever = FinancialDataRetriever()

# Get data for Apple Inc.
data = retriever.extract_ttm_metrics("AAPL")
print(f"Revenue: ${data['total_revenue_ttm']:,.0f}")
```

### Multiple Companies
```python
# Analyze tech companies
tickers = ["AAPL", "MSFT", "GOOGL", "AMZN"]
df = retriever.get_multiple_companies(tickers)

# Export to CSV
retriever.export_to_csv(df, "tech_companies.csv")
```

### With Configuration
```python
import config

# Use predefined sector tickers
tech_tickers = config.get_tickers_by_sector("tech")
df = retriever.get_multiple_companies(tech_tickers)
```

## AWS S3 Integration (Optional)

1. **Configure AWS credentials:**
   ```bash
   aws configure
   ```

2. **Use S3 in your code:**
   ```python
   # Initialize with AWS profile
   retriever = FinancialDataRetriever(aws_profile="default")
   
   # Upload to S3
   retriever.save_to_s3(df, "my-bucket", "financial-data.csv")
   ```

## Troubleshooting

### Common Issues

1. **Import errors:** Make sure all dependencies are installed
2. **API rate limits:** Add delays between API calls
3. **Missing data:** Some companies may not have complete financial data
4. **Network issues:** Check internet connection for API access

### Package Versions

This application has been tested with:
- Python 3.8+
- pandas 1.5.0+
- numpy 1.21.0+
- yfinance 0.2.0+
- boto3 1.26.0+

## Files Overview

- `financial_data_app.py` - Main application with TTM calculation algorithms
- `config.py` - Configuration settings and ticker lists
- `requirements.txt` - Python dependencies
- `README.md` - Comprehensive documentation
- `test_app.py` - Test suite for verification 