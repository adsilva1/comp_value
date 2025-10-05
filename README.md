# Financial Data Application

A Python backend application that retrieves Trailing Twelve Months (TTM) financial metrics from Yahoo Finance using the yfinance API. This application demonstrates advanced financial data processing algorithms using pandas, numpy, and boto3 for AWS integration.

## Overview

This application focuses on extracting three key financial metrics from company income statements:
1. **Total Revenue (TTM)** - Company's total income from operations over the last 12 months
2. **EBIT (TTM)** - Earnings Before Interest and Tax, representing operating profitability
3. **Interest Expense (TTM)** - Cost of debt financing over the last 12 months

## Key Features

- **TTM Calculation Algorithm**: Automatically sums the most recent 4 quarters of financial data
- **Data Quality Validation**: Checks for data consistency and flags suspicious patterns
- **Multi-Company Processing**: Batch processing for multiple companies with error handling
- **Export Capabilities**: CSV export and AWS S3 integration
- **Comprehensive Logging**: Detailed logging for monitoring and debugging

## Installation

1. Navigate to the comp_values directory:
```bash
cd comp_values
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Configure AWS credentials for S3 integration:
```bash
aws configure
```

## Usage

### Basic Usage

```python
from financial_data_app import FinancialDataRetriever

# Initialize the retriever
retriever = FinancialDataRetriever()

# Get TTM metrics for a single company
metrics = retriever.extract_ttm_metrics("AAPL")
print(f"Revenue TTM: ${metrics['total_revenue_ttm']:,.0f}")
print(f"EBIT TTM: ${metrics['ebit_ttm']:,.0f}")
print(f"Interest Expense TTM: ${metrics['interest_expense_ttm']:,.0f}")
```

### Multiple Companies Analysis

```python
# Analyze multiple companies
tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"]
df = retriever.get_multiple_companies(tickers)

# Export results
retriever.export_to_csv(df, "financial_analysis.csv")
```

### AWS S3 Integration

```python
# Initialize with AWS profile
retriever = FinancialDataRetriever(aws_profile="your-profile")

# Upload to S3
retriever.save_to_s3(df, "your-bucket", "financial-data/analysis.csv")
```

## Algorithm Details

### TTM Calculation Algorithm

The Trailing Twelve Months calculation works by:

1. **Data Retrieval**: Fetches quarterly financial statements from Yahoo Finance
2. **Period Identification**: Identifies the most recent 4 quarters of data
3. **Data Summation**: Sums the values across the 4 quarters
4. **Data Validation**: Checks for missing or inconsistent data
5. **Quality Assessment**: Validates relationships between metrics

```python
# TTM Revenue = Q1 + Q2 + Q3 + Q4 (most recent quarters)
ttm_revenue = sum(quarterly_revenue[-4:])
```

### Data Quality Validation

The application includes sophisticated data quality checks:

- **Missing Data Detection**: Identifies incomplete financial records
- **Relationship Validation**: Checks if EBIT margins are reasonable
- **Anomaly Detection**: Flags unusual patterns (e.g., negative revenue)
- **Consistency Checks**: Validates data across different periods

### Error Handling

- **Graceful Degradation**: Continues processing other companies if one fails
- **Comprehensive Logging**: Detailed error messages and processing logs
- **Data Fallback**: Multiple field name attempts for different data formats
- **Timeout Protection**: Handles API rate limiting and connection issues

## Framework Details

### yfinance API

The application uses the yfinance library, which provides:
- **Free Access**: No API key required for basic financial data
- **Comprehensive Data**: Income statements, balance sheets, cash flows
- **Real-time Updates**: Quarterly financial data updated regularly
- **Multiple Markets**: Support for global stock exchanges

### Pandas Data Processing

Pandas is used for:
- **DataFrame Operations**: Efficient data manipulation and analysis
- **Missing Data Handling**: Forward-fill and interpolation techniques
- **Data Aggregation**: Summing quarterly data for TTM calculations
- **Export Functions**: CSV, Excel, and database export capabilities

### NumPy Mathematical Operations

NumPy provides:
- **Numerical Computations**: Fast mathematical operations on large datasets
- **Array Operations**: Efficient handling of financial time series
- **Statistical Functions**: Data validation and quality metrics
- **Performance Optimization**: Vectorized operations for speed

### Boto3 AWS Integration

Boto3 enables:
- **S3 Storage**: Upload financial data to AWS S3 buckets
- **Authentication**: Secure AWS credential management
- **Batch Operations**: Efficient bulk data uploads
- **Error Handling**: Robust cloud storage error management

## Data Structure

The application returns data in the following structure:

```python
{
    'ticker': 'AAPL',
    'total_revenue_ttm': 394328000000,
    'ebit_ttm': 119437000000,
    'interest_expense_ttm': 2645000000,
    'data_date': '2024-01-15',
    'data_quality': 'good',
    'periods_used': 4
}
```

## Limitations and Considerations

1. **Data Availability**: Some companies may not have complete quarterly data
2. **API Rate Limits**: Yahoo Finance may limit request frequency
3. **Data Accuracy**: Financial data is provided as-is from Yahoo Finance
4. **Currency**: All financial figures are in the company's reporting currency
5. **Timing**: Data is updated quarterly, typically with a delay

## Financial Concepts Explained

### Trailing Twelve Months (TTM)
TTM represents the most recent 12 months of financial data, providing a current view of company performance regardless of when you're analyzing the data.

### EBIT (Earnings Before Interest and Tax)
EBIT measures a company's operating profitability by excluding the impact of financing decisions (interest) and tax strategies. It's calculated as:
- Method 1: Operating Income
- Method 2: Net Income + Interest Expense + Tax Expense

### Interest Expense
The cost of borrowing money, representing the financial burden of debt. Higher interest expense indicates more debt or higher borrowing costs.

## Running the Application

To run the main application:

```bash
python financial_data_app.py
```

This will:
1. Analyze Apple Inc. (AAPL) as a single company example
2. Process multiple tech companies for comparison
3. Export results to a CSV file
4. Display algorithm explanations and results

## Contributing

This application is designed for educational purposes to demonstrate financial data processing algorithms. Feel free to extend it with additional metrics or analysis capabilities.

## License

This project is for educational use. Please respect Yahoo Finance's terms of service when using their data. 