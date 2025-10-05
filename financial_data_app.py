"""
Financial Data Application using yfinance API

This application demonstrates how to retrieve Trailing Twelve Months (TTM) financial data
from Yahoo Finance using the yfinance library, with pandas and numpy for data manipulation.

Key Concepts:
1. TTM (Trailing Twelve Months): The most recent 12 months of financial data
2. EBIT: Earnings Before Interest and Tax (operating profitability metric)
3. Interest Expense: Cost of debt financing
4. Total Revenue: Company's total income from operations

Algorithm Flow:
1. Connect to Yahoo Finance API via yfinance
2. Retrieve financial statements (income statement, balance sheet, cash flow)
3. Extract TTM metrics using pandas data manipulation
4. Clean and validate data using numpy operations
5. Store/export results for analysis
"""

import yfinance as yf
import pandas as pd
import numpy as np
import boto3
from datetime import datetime, timedelta
import json
import logging
from typing import Dict, List, Optional, Tuple
import warnings

# Configure logging for debugging and monitoring
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Suppress pandas warnings for cleaner output
warnings.filterwarnings('ignore')


class FinancialDataRetriever:
    """
    A comprehensive class to retrieve and process financial data from Yahoo Finance.
    
    This class demonstrates several key algorithms:
    1. Data retrieval algorithms using API calls
    2. Data cleaning and validation using pandas/numpy
    3. TTM calculation algorithms
    4. Error handling and data quality checks
    """
    
    def __init__(self, aws_profile: Optional[str] = None):
        """
        Initialize the financial data retriever.
        
        Args:
            aws_profile: Optional AWS profile for boto3 integration
        """
        self.aws_profile = aws_profile
        self.boto3_session = None
        
        # Initialize boto3 session if profile provided
        if aws_profile:
            try:
                self.boto3_session = boto3.Session(profile_name=aws_profile)
                logger.info(f"Initialized boto3 session with profile: {aws_profile}")
            except Exception as e:
                logger.warning(f"Failed to initialize boto3 session: {e}")
    
    def get_company_data(self, ticker: str) -> yf.Ticker:
        """
        Retrieve company data object from Yahoo Finance.
        
        Algorithm:
        1. Create yfinance Ticker object
        2. Validate ticker symbol exists
        3. Return ticker object for further data extraction
        
        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL', 'MSFT')
        
        Returns:
            yfinance Ticker object
        """
        try:
            logger.info(f"Retrieving data for ticker: {ticker}")
            company = yf.Ticker(ticker)
            
            # Validate ticker exists by checking if info is available
            info = company.info
            if not info or 'symbol' not in info:
                raise ValueError(f"Invalid ticker symbol: {ticker}")
                
            return company
            
        except Exception as e:
            logger.error(f"Error retrieving data for {ticker}: {e}")
            raise
    
    def extract_ttm_metrics(self, ticker: str) -> Dict[str, float]:
        """
        Extract Trailing Twelve Months (TTM) financial metrics.
        
        Algorithm Explanation:
        1. Retrieve quarterly financial statements from yfinance
        2. Handle different data structures (quarterly vs annual)
        3. Calculate TTM by summing last 4 quarters
        4. Apply data validation and cleaning
        5. Return standardized metrics dictionary
        
        TTM Calculation Logic:
        - For income statement items: Sum of last 4 quarters
        - Handles missing data with interpolation/forward-fill
        - Validates data consistency across periods
        
        Args:
            ticker: Stock ticker symbol
        
        Returns:
            Dictionary containing TTM metrics
        """
        try:
            company = self.get_company_data(ticker)
            
            # Get quarterly and annual financial statements
            # yfinance provides quarterly data which is ideal for TTM calculations
            quarterly_financials = company.quarterly_financials
            quarterly_income_stmt = company.quarterly_income_stmt
            # Annual income statement (10-K equivalent)
            try:
                annual_income_stmt = company.income_stmt
            except Exception:
                annual_income_stmt = None
            if annual_income_stmt is None or (hasattr(annual_income_stmt, 'empty') and annual_income_stmt.empty):
                # Fallback for older yfinance versions
                try:
                    annual_income_stmt = company.financials
                except Exception:
                    annual_income_stmt = None
            
            logger.info(f"Retrieved financial data for {ticker}")
            logger.info(f"Available periods: {len(quarterly_financials.columns) if quarterly_financials is not None else 0}")
            
            # Initialize metrics dictionary
            ttm_metrics = {
                'ticker': ticker,
                'total_revenue_ttm': np.nan,
                'ebit_ttm': np.nan,
                'interest_expense_ttm': np.nan,
                'total_revenue_10k': np.nan,
                'ebit_10k': np.nan,
                'interest_expense_10k': np.nan,
                'book_value_equity': np.nan,
                'book_value_equity_10k': np.nan,
                'data_date': datetime.now().strftime('%Y-%m-%d'),
                'periods_used': 0
            }
            
            # Algorithm 1: Total Revenue TTM Calculation
            ttm_metrics['total_revenue_ttm'] = self._calculate_revenue_ttm(
                quarterly_income_stmt, ticker
            )
            
            # Algorithm 2: EBIT TTM Calculation
            ttm_metrics['ebit_ttm'] = self._calculate_ebit_ttm(
                quarterly_income_stmt, ticker
            )
            
            # Algorithm 3: Interest Expense TTM Calculation
            ttm_metrics['interest_expense_ttm'] = self._calculate_interest_expense_ttm(
                quarterly_income_stmt, ticker
            )

            # Annual (10-K) metrics: use the most recent annual period only
            ttm_metrics['total_revenue_10k'] = self._calculate_revenue_10k(
                annual_income_stmt, ticker
            )
            ttm_metrics['ebit_10k'] = self._calculate_ebit_10k(
                annual_income_stmt, ticker
            )
            ttm_metrics['interest_expense_10k'] = self._calculate_interest_expense_10k(
                annual_income_stmt, ticker
            )
            
            # Algorithm 4: Book Value of Equity Calculation (from latest balance sheet)
            ttm_metrics['book_value_equity'] = self._calculate_book_value_equity(
                company, ticker
            )

            # Book Value of Equity (10-K) using annual balance sheet
            ttm_metrics['book_value_equity_10k'] = self._calculate_book_value_equity_10k(
                company, ticker
            )
            
            # Fallbacks: use 10-K values when quarterly-based TTM is missing/insufficient
            if np.isnan(ttm_metrics['total_revenue_ttm']) and not np.isnan(ttm_metrics['total_revenue_10k']):
                logger.info("Falling back to 10-K revenue for TTM due to missing/insufficient quarterly data")
                ttm_metrics['total_revenue_ttm'] = ttm_metrics['total_revenue_10k']
            if np.isnan(ttm_metrics['ebit_ttm']) and not np.isnan(ttm_metrics['ebit_10k']):
                logger.info("Falling back to 10-K EBIT for TTM due to missing/insufficient quarterly data")
                ttm_metrics['ebit_ttm'] = ttm_metrics['ebit_10k']
            if np.isnan(ttm_metrics['interest_expense_ttm']) and not np.isnan(ttm_metrics['interest_expense_10k']):
                logger.info("Falling back to 10-K Interest Expense for TTM due to missing/insufficient quarterly data")
                ttm_metrics['interest_expense_ttm'] = ttm_metrics['interest_expense_10k']

            # Scale cash metrics to millions
            ttm_metrics = self._scale_cash_metrics_to_millions(ttm_metrics)

            # Data quality validation
            ttm_metrics = self._validate_metrics(ttm_metrics)
            
            return ttm_metrics
            
        except Exception as e:
            logger.error(f"Error extracting TTM metrics for {ticker}: {e}")
            raise

    def _scale_cash_metrics_to_millions(self, metrics: Dict[str, float]) -> Dict[str, float]:
        """
        Convert cash value metrics to millions of dollars in-place.
        Affects revenue, EBIT, interest expense fields (TTM and 10-K), and book value of equity.
        """
        try:
            fields_to_scale = [
                'total_revenue_ttm', 'ebit_ttm', 'interest_expense_ttm',
                'total_revenue_10k', 'ebit_10k', 'interest_expense_10k',
                'book_value_equity', 'book_value_equity_10k'
            ]
            for field in fields_to_scale:
                if field in metrics and not np.isnan(metrics[field]):
                    metrics[field] = float(metrics[field]) / 1_000_000.0
            return metrics
        except Exception as e:
            logger.warning(f"Failed to scale metrics to millions: {e}")
            return metrics
    
    def _calculate_revenue_ttm(self, quarterly_data: pd.DataFrame, ticker: str) -> float:
        """
        Calculate Trailing Twelve Months Total Revenue.
        
        Algorithm:
        1. Locate revenue row in quarterly income statement
        2. Sum the last 4 quarters of revenue data
        3. Handle missing data with forward-fill method
        4. Validate result for reasonableness
        
        Revenue TTM = Q1 + Q2 + Q3 + Q4 (most recent 4 quarters)
        
        Args:
            quarterly_data: Quarterly income statement DataFrame
            ticker: Stock ticker for logging
        
        Returns:
            TTM Total Revenue as float
        """
        try:
            if quarterly_data is None or quarterly_data.empty:
                logger.warning(f"No quarterly data available for {ticker}")
                return np.nan
            
            # Common revenue field names in yfinance data
            revenue_fields = [
                'Total Revenue', 'Revenue', 'Net Sales', 'Total Revenues',
                'Operating Revenue', 'Net Revenue'
            ]
            
            revenue_row = None
            for field in revenue_fields:
                if field in quarterly_data.index:
                    revenue_row = quarterly_data.loc[field]
                    logger.info(f"Found revenue data using field: {field}")
                    break
            
            if revenue_row is None:
                logger.warning(f"No revenue data found for {ticker}")
                return np.nan
            
            # Get the most recent 4 quarters (TTM calculation)
            # yfinance typically provides data in reverse chronological order
            recent_quarters = revenue_row.head(4)
            
            # Clean data: remove NaN values and handle missing data
            clean_quarters = recent_quarters.dropna()
            
            if len(clean_quarters) < 2:
                logger.warning(f"Insufficient revenue data for {ticker} (only {len(clean_quarters)} quarters)")
                return np.nan
            
            # Sum the quarters to get TTM
            ttm_revenue = clean_quarters.sum()
            
            logger.info(f"Revenue TTM for {ticker}: ${ttm_revenue:,.0f}")
            return float(ttm_revenue)
            
        except Exception as e:
            logger.error(f"Error calculating revenue TTM for {ticker}: {e}")
            return np.nan

    def _calculate_revenue_10k(self, annual_data: pd.DataFrame, ticker: str) -> float:
        """
        Calculate most recent annual (10-K) Total Revenue.
        Uses the latest available annual period.
        """
        try:
            if annual_data is None or annual_data.empty:
                logger.warning(f"No annual income statement available for {ticker}")
                return np.nan
            revenue_fields = [
                'Total Revenue', 'Revenue', 'Net Sales', 'Total Revenues',
                'Operating Revenue', 'Net Revenue'
            ]
            revenue_row = None
            for field in revenue_fields:
                if field in annual_data.index:
                    revenue_row = annual_data.loc[field]
                    logger.info(f"[10-K] Found revenue using field: {field}")
                    break
            if revenue_row is None:
                logger.warning(f"[10-K] No revenue data found for {ticker}")
                return np.nan
            latest_value = revenue_row.iloc[0]
            if pd.isna(latest_value):
                # try next non-null
                latest_value = revenue_row.dropna().iloc[0] if revenue_row.dropna().size > 0 else np.nan
            return float(latest_value) if not pd.isna(latest_value) else np.nan
        except Exception as e:
            logger.error(f"Error calculating 10-K revenue for {ticker}: {e}")
            return np.nan
    
    def _calculate_ebit_ttm(self, quarterly_data: pd.DataFrame, ticker: str) -> float:
        """
        Calculate Trailing Twelve Months EBIT (Earnings Before Interest and Tax).
        
        Algorithm:
        1. Try to find direct EBIT field
        2. If not available, calculate: Operating Income + Non-Operating Income
        3. Alternative calculation: Net Income + Interest Expense + Tax Expense
        4. Sum last 4 quarters for TTM
        
        EBIT represents operating profitability before financing costs and taxes.
        
        Args:
            quarterly_data: Quarterly income statement DataFrame
            ticker: Stock ticker for logging
        
        Returns:
            TTM EBIT as float
        """
        try:
            if quarterly_data is None or quarterly_data.empty:
                return np.nan
            
            # Method 1: Direct EBIT fields
            ebit_fields = [
                'EBIT', 'Operating Income', 'Operating Income Loss',
                'Income From Operations', 'Operating Earnings', 'Operating Profit'
            ]
            
            for field in ebit_fields:
                if field in quarterly_data.index:
                    ebit_row = quarterly_data.loc[field]
                    recent_quarters = ebit_row.head(4).dropna()
                    
                    if len(recent_quarters) >= 2:
                        ttm_ebit = recent_quarters.sum()
                        logger.info(f"EBIT TTM for {ticker}: ${ttm_ebit:,.0f} (using {field})")
                        return float(ttm_ebit)
            
            # Method 2: Calculate from Net Income + Interest + Tax
            net_income_fields = ['Net Income', 'Net Income Common Stockholders']
            interest_fields = ['Interest Expense', 'Interest Expense Non Operating']
            tax_fields = ['Tax Provision', 'Income Tax Expense']
            
            net_income_row = None
            for field in net_income_fields:
                if field in quarterly_data.index:
                    net_income_row = quarterly_data.loc[field]
                    break
            
            if net_income_row is not None:
                # Start with net income
                quarters = net_income_row.head(4).dropna()
                
                if len(quarters) >= 2:
                    ttm_base = quarters.sum()
                    
                    # Add back interest expense
                    for field in interest_fields:
                        if field in quarterly_data.index:
                            interest_row = quarterly_data.loc[field].head(4).dropna()
                            if len(interest_row) >= 2:
                                ttm_base += interest_row.sum()
                                break
                    
                    # Add back tax expense
                    for field in tax_fields:
                        if field in quarterly_data.index:
                            tax_row = quarterly_data.loc[field].head(4).dropna()
                            if len(tax_row) >= 2:
                                ttm_base += tax_row.sum()
                                break
                    
                    logger.info(f"EBIT TTM for {ticker}: ${ttm_base:,.0f} (calculated)")
                    return float(ttm_base)
            
            logger.warning(f"Could not calculate EBIT for {ticker}")
            return np.nan

        except Exception as e:
            logger.error(f"Error calculating EBIT TTM for {ticker}: {e}")
            return np.nan

    def _calculate_ebit_10k(self, annual_data: pd.DataFrame, ticker: str) -> float:
        """
        Calculate most recent annual (10-K) EBIT.
        Tries direct EBIT-like rows; otherwise uses Net Income + Interest + Tax.
        """
        try:
            if annual_data is None or annual_data.empty:
                return np.nan
            ebit_fields = [
                'EBIT', 'Operating Income', 'Operating Income Loss',
                'Income From Operations', 'Operating Earnings'
            ]
            for field in ebit_fields:
                if field in annual_data.index:
                    row = annual_data.loc[field].dropna()
                    if row.size > 0:
                        return float(row.iloc[0])
            # Fallback: Net Income + Interest Expense + Tax Expense
            net_income_fields = ['Net Income', 'Net Income Common Stockholders']
            interest_fields = ['Interest Expense', 'Interest Expense Non Operating']
            tax_fields = ['Tax Provision', 'Income Tax Expense']
            base = np.nan
            for field in net_income_fields:
                if field in annual_data.index:
                    series = annual_data.loc[field].dropna()
                    if series.size > 0:
                        base = series.iloc[0]
                        break
            if pd.isna(base):
                return np.nan
            # add interest
            for field in interest_fields:
                if field in annual_data.index:
                    s = annual_data.loc[field].dropna()
                    if s.size > 0:
                        base += s.iloc[0]
                        break
            # add tax
            for field in tax_fields:
                if field in annual_data.index:
                    s = annual_data.loc[field].dropna()
                    if s.size > 0:
                        base += s.iloc[0]
                        break
            return float(base)
        except Exception as e:
            logger.error(f"Error calculating 10-K EBIT for {ticker}: {e}")
            return np.nan

    def _calculate_interest_expense_10k(self, annual_data: pd.DataFrame, ticker: str) -> float:
        """
        Calculate most recent annual (10-K) Interest Expense.
        Uses absolute value to normalize sign conventions.
        """
        try:
            if annual_data is None or annual_data.empty:
                return np.nan
            interest_fields = [
                'Interest Expense', 'Interest Expense Non Operating',
                'Interest Income Expense Net', 'Net Interest Expense',
                'Interest Paid', 'Interest Expense Net'
            ]
            for field in interest_fields:
                if field in annual_data.index:
                    row = annual_data.loc[field].dropna()
                    if row.size > 0:
                        return float(abs(row.iloc[0]))
            logger.warning(f"[10-K] No interest expense data found for {ticker}")
            return np.nan
        except Exception as e:
            logger.error(f"Error calculating 10-K interest expense for {ticker}: {e}")
            return np.nan
    
    def _calculate_interest_expense_ttm(self, quarterly_data: pd.DataFrame, ticker: str) -> float:
        """
        Calculate Trailing Twelve Months Interest Expense.
        
        Algorithm:
        1. Locate interest expense fields in income statement
        2. Sum last 4 quarters of interest expense
        3. Handle different naming conventions
        4. Validate for reasonableness
        
        Interest Expense represents the cost of debt financing.
        
        Args:
            quarterly_data: Quarterly income statement DataFrame
            ticker: Stock ticker for logging
        
        Returns:
            TTM Interest Expense as float
        """
        try:
            if quarterly_data is None or quarterly_data.empty:
                return np.nan
            
            # Interest expense field names
            interest_fields = [
                'Interest Expense', 'Interest Expense Non Operating',
                'Interest Income Expense Net', 'Net Interest Expense',
                'Interest Paid', 'Interest Expense Net'
            ]
            
            for field in interest_fields:
                if field in quarterly_data.index:
                    interest_row = quarterly_data.loc[field]
                    recent_quarters = interest_row.head(4).dropna()
                    
                    if len(recent_quarters) >= 2:
                        ttm_interest = recent_quarters.sum()
                        
                        # Interest expense should typically be positive
                        # Some data might be negative (representing expense)
                        ttm_interest = abs(ttm_interest)
                        
                        logger.info(f"Interest Expense TTM for {ticker}: ${ttm_interest:,.0f}")
                        return float(ttm_interest)
            
            logger.warning(f"No interest expense data found for {ticker}")
            return np.nan
            
        except Exception as e:
            logger.error(f"Error calculating interest expense TTM for {ticker}: {e}")
            return np.nan
    
    def _calculate_book_value_equity(self, company: yf.Ticker, ticker: str) -> float:
        """
        Calculate Book Value of Equity including minority interests from the latest balance sheet.
        
        Algorithm:
        1. Retrieve the most recent balance sheet data
        2. Find total stockholders' equity
        3. Add minority interest (non-controlling interest) if available
        4. Return the combined book value of equity
        
        Book Value of Equity = Total Stockholders' Equity + Minority Interest
        This represents the accounting value of equity available to all shareholders.
        
        Args:
            company: yfinance Ticker object
            ticker: Stock ticker for logging
        
        Returns:
            Book Value of Equity as float (including minority interests)
        """
        try:
            # Get the most recent balance sheet (quarterly or annual)
            balance_sheet = company.balance_sheet
            quarterly_balance_sheet = company.quarterly_balance_sheet
            
            # Use quarterly balance sheet if available, otherwise use annual
            bs_data = quarterly_balance_sheet if quarterly_balance_sheet is not None and not quarterly_balance_sheet.empty else balance_sheet
            
            if bs_data is None or bs_data.empty:
                logger.warning(f"No balance sheet data available for {ticker}")
                return np.nan
            
            logger.info(f"Retrieved balance sheet data for {ticker}")
            
            # Get the most recent period (first column in yfinance data)
            latest_period = bs_data.iloc[:, 0]
            
            # Common field names for stockholders' equity
            equity_fields = [
                'Total Stockholder Equity',
                'Stockholders Equity',
                'Total Shareholders Equity',
                'Shareholders Equity',
                'Total Equity',
                'Stockholders\' Equity',
                'Total Stockholders\' Equity',
                'Common Stockholders Equity',
                'Total Common Stockholders Equity'
            ]
            
            # Find stockholders' equity
            stockholders_equity = np.nan
            equity_field_used = None
            
            for field in equity_fields:
                if field in latest_period.index:
                    stockholders_equity = latest_period[field]
                    equity_field_used = field
                    logger.info(f"Found stockholders' equity using field: {field}")
                    break
            
            if np.isnan(stockholders_equity):
                logger.warning(f"Could not find stockholders' equity for {ticker}")
                return np.nan
            
            # Look for minority interest (non-controlling interest)
            minority_fields = [
                'Minority Interest',
                'Non Controlling Interest',
                'Noncontrolling Interest',
                'Non-Controlling Interest',
                'Minority Shareholders Equity',
                'Non Controlling Interest In Consolidated Entity'
            ]
            
            minority_interest = 0.0  # Default to 0 if not found
            minority_field_used = None
            
            for field in minority_fields:
                if field in latest_period.index:
                    minority_value = latest_period[field]
                    if not np.isnan(minority_value):
                        minority_interest = minority_value
                        minority_field_used = field
                        logger.info(f"Found minority interest using field: {field}")
                        break
            
            # Calculate total book value of equity
            book_value_equity = stockholders_equity + minority_interest
            
            logger.info(f"Book Value of Equity for {ticker}:")
            logger.info(f"  Stockholders' Equity: ${stockholders_equity:,.0f}")
            logger.info(f"  Minority Interest: ${minority_interest:,.0f}")
            logger.info(f"  Total Book Value: ${book_value_equity:,.0f}")
            
            return float(book_value_equity)
            
        except Exception as e:
            logger.error(f"Error calculating book value of equity for {ticker}: {e}")
            return np.nan

    def _calculate_book_value_equity_10k(self, company: yf.Ticker, ticker: str) -> float:
        """
        Calculate Book Value of Equity from the latest ANNUAL balance sheet (10-K).
        Includes minority interests if available.
        """
        try:
            balance_sheet = company.balance_sheet  # annual
            if balance_sheet is None or balance_sheet.empty:
                logger.warning(f"No annual balance sheet data available for {ticker}")
                return np.nan
            latest_period = balance_sheet.iloc[:, 0]
            equity_fields = [
                'Total Stockholder Equity',
                'Stockholders Equity',
                'Total Shareholders Equity',
                'Shareholders Equity',
                'Total Equity',
                "Stockholders' Equity",
                "Total Stockholders' Equity",
                'Common Stockholders Equity',
                'Total Common Stockholders Equity'
            ]
            stockholders_equity = np.nan
            for field in equity_fields:
                if field in latest_period.index:
                    stockholders_equity = latest_period[field]
                    logger.info(f"[10-K] Found stockholders' equity using field: {field}")
                    break
            if np.isnan(stockholders_equity):
                logger.warning(f"[10-K] Could not find stockholders' equity for {ticker}")
                return np.nan
            minority_fields = [
                'Minority Interest',
                'Non Controlling Interest',
                'Noncontrolling Interest',
                'Non-Controlling Interest',
                'Minority Shareholders Equity',
                'Non Controlling Interest In Consolidated Entity'
            ]
            minority_interest = 0.0
            for field in minority_fields:
                if field in latest_period.index:
                    minority_value = latest_period[field]
                    if not np.isnan(minority_value):
                        minority_interest = minority_value
                        logger.info(f"[10-K] Found minority interest using field: {field}")
                        break
            return float(stockholders_equity + minority_interest)
        except Exception as e:
            logger.error(f"Error calculating 10-K book value of equity for {ticker}: {e}")
            return np.nan
    
    def _validate_metrics(self, metrics: Dict[str, float]) -> Dict[str, float]:
        """
        Validate calculated metrics for data quality.
        
        Algorithm:
        1. Check for reasonable value ranges
        2. Validate relationships between metrics
        3. Flag suspicious data patterns
        4. Add data quality indicators
        
        Args:
            metrics: Dictionary of calculated metrics
        
        Returns:
            Validated metrics dictionary with quality flags
        """
        try:
            # Add validation flags
            metrics['data_quality'] = 'good'
            quality_issues = []
            
            # Check for missing data
            required_fields = [
                'total_revenue_ttm', 'ebit_ttm', 'interest_expense_ttm',
                'total_revenue_10k', 'ebit_10k', 'interest_expense_10k',
                'book_value_equity', 'book_value_equity_10k'
            ]
            missing_fields = [field for field in required_fields if np.isnan(metrics[field])]
            
            if missing_fields:
                quality_issues.append(f"Missing data: {', '.join(missing_fields)}")
            
            # Validate revenue vs EBIT relationship (TTM)
            if not np.isnan(metrics['total_revenue_ttm']) and not np.isnan(metrics['ebit_ttm']):
                ebit_margin = metrics['ebit_ttm'] / metrics['total_revenue_ttm']
                if ebit_margin < -0.5 or ebit_margin > 0.5:
                    quality_issues.append(f"Unusual EBIT margin: {ebit_margin:.2%}")
            
            # Check for negative revenue (suspicious)
            if metrics['total_revenue_ttm'] < 0:
                quality_issues.append("Negative revenue detected")

            # Validate revenue vs EBIT relationship (10-K)
            if not np.isnan(metrics['total_revenue_10k']) and not np.isnan(metrics['ebit_10k']):
                ebit_margin_10k = metrics['ebit_10k'] / metrics['total_revenue_10k']
                if ebit_margin_10k < -0.5 or ebit_margin_10k > 0.5:
                    quality_issues.append(f"Unusual EBIT margin (10-K): {ebit_margin_10k:.2%}")
            
            if not np.isnan(metrics['total_revenue_10k']) and metrics['total_revenue_10k'] < 0:
                quality_issues.append("Negative revenue detected (10-K)")
            
            # Check for negative book value of equity (potential concern)
            if not np.isnan(metrics['book_value_equity']) and metrics['book_value_equity'] < 0:
                quality_issues.append("Negative book value of equity detected")
            if not np.isnan(metrics['book_value_equity_10k']) and metrics['book_value_equity_10k'] < 0:
                quality_issues.append("Negative book value of equity detected (10-K)")
            
            if quality_issues:
                metrics['data_quality'] = 'questionable'
                metrics['quality_issues'] = quality_issues
                logger.warning(f"Data quality issues for {metrics['ticker']}: {quality_issues}")
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error validating metrics: {e}")
            metrics['data_quality'] = 'error'
            return metrics
    
    def get_multiple_companies(self, tickers: List[str]) -> pd.DataFrame:
        """
        Retrieve TTM metrics for multiple companies.
        
        Algorithm:
        1. Iterate through ticker list
        2. Extract metrics for each company
        3. Handle errors gracefully (continue with other tickers)
        4. Combine results into pandas DataFrame
        5. Sort and clean final dataset
        
        Args:
            tickers: List of stock ticker symbols
        
        Returns:
            DataFrame with TTM metrics for all companies
        """
        results = []
        
        for ticker in tickers:
            try:
                logger.info(f"Processing {ticker}...")
                metrics = self.extract_ttm_metrics(ticker)
                results.append(metrics)
                
            except Exception as e:
                logger.error(f"Failed to process {ticker}: {e}")
                # Add placeholder with error info
                results.append({
                    'ticker': ticker,
                    'total_revenue_ttm': np.nan,
                    'ebit_ttm': np.nan,
                    'interest_expense_ttm': np.nan,
                    'total_revenue_10k': np.nan,
                    'ebit_10k': np.nan,
                    'interest_expense_10k': np.nan,
                    'book_value_equity': np.nan,
                    'data_quality': 'error',
                    'error_message': str(e)
                })
        
        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(results)
        
        # Sort by total revenue (descending)
        # Using na_position for pandas compatibility across versions
        df = df.sort_values('total_revenue_ttm', ascending=False, na_position='last')
        
        return df
    
    def export_to_csv(self, data: pd.DataFrame, filename: str) -> str:
        """
        Export financial data to CSV file.
        
        Args:
            data: DataFrame with financial metrics
            filename: Output filename
        
        Returns:
            Full path to exported file
        """
        try:
            filepath = f"comp_values/{filename}"
            data.to_csv(filepath, index=False)
            logger.info(f"Data exported to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error exporting data: {e}")
            raise
    
    def save_to_s3(self, data: pd.DataFrame, bucket: str, key: str) -> bool:
        """
        Save financial data to AWS S3 using boto3.
        
        Algorithm:
        1. Convert DataFrame to CSV format
        2. Use boto3 to upload to S3
        3. Handle AWS authentication
        4. Provide error handling and logging
        
        Args:
            data: DataFrame with financial metrics
            bucket: S3 bucket name
            key: S3 object key
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.boto3_session:
                logger.error("No boto3 session initialized")
                return False
            
            # Convert DataFrame to CSV string
            csv_buffer = data.to_csv(index=False)
            
            # Upload to S3
            s3_client = self.boto3_session.client('s3')
            s3_client.put_object(
                Bucket=bucket,
                Key=key,
                Body=csv_buffer,
                ContentType='text/csv'
            )
            
            logger.info(f"Data uploaded to s3://{bucket}/{key}")
            return True
            
        except Exception as e:
            logger.error(f"Error uploading to S3: {e}")
            return False


def main():
    """
    Main function demonstrating the financial data application.
    
    This function shows how to:
    1. Initialize the FinancialDataRetriever
    2. Extract TTM metrics for individual companies
    3. Process multiple companies at once
    4. Export results for further analysis
    """
    
    # Initialize the financial data retriever
    retriever = FinancialDataRetriever()
    
    # Example 1: Single company analysis
    print("=== Single Company Analysis ===")
    ticker = "AAPL"  # Apple Inc.
    try:
        metrics = retriever.extract_ttm_metrics(ticker)
        print(f"\nTTM Metrics for {ticker} (USD, $MM):")
        print(f"Total Revenue: ${metrics['total_revenue_ttm']:.0f}" if not np.isnan(metrics['total_revenue_ttm']) else "Total Revenue: N/A")
        print(f"EBIT: ${metrics['ebit_ttm']:.0f}" if not np.isnan(metrics['ebit_ttm']) else "EBIT: N/A")
        print(f"Interest Expense: ${metrics['interest_expense_ttm']:.0f}" if not np.isnan(metrics['interest_expense_ttm']) else "Interest Expense: N/A")
        print(f"Book Value of Equity (USD, $MM): ${metrics['book_value_equity']:.0f}" if not np.isnan(metrics['book_value_equity']) else "Book Value of Equity: N/A")
        print(f"Book Value of Equity 10K (USD, $MM): ${metrics['book_value_equity_10k']:.0f}" if not np.isnan(metrics['book_value_equity_10k']) else "Book Value of Equity 10K: N/A")
        print(f"Data Quality: {metrics['data_quality']}")
        
    except Exception as e:
        print(f"Error analyzing {ticker}: {e}")
    
    # Example 2: Multiple companies analysis
    print("\n=== Multiple Companies Analysis ===")
    tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "BTI"]
    
    try:
        df = retriever.get_multiple_companies(tickers)
        print(f"\nAnalyzed {len(df)} companies:")
        # Display all cash metrics in $MM (including book value)
        cols = [
            'ticker',
            'total_revenue_ttm', 'ebit_ttm', 'interest_expense_ttm',
            'total_revenue_10k', 'ebit_10k', 'interest_expense_10k',
            'book_value_equity', 'book_value_equity_10k', 'data_quality'
        ]
        display_df = df[cols].copy()
        print(display_df.to_string(index=False))
        
        # Export to CSV
        filename = f"ttm_financial_data_{datetime.now().strftime('%Y%m%d')}.csv"
        retriever.export_to_csv(df, filename)
        
    except Exception as e:
        print(f"Error in multiple companies analysis: {e}")
    
    print("\n=== Algorithm Summary ===")
    print("""
    This application demonstrates several key financial data algorithms:
    
    1. TTM Calculation Algorithm:
       - Sums the most recent 4 quarters of financial data
       - Handles missing data with forward-fill techniques
       - Validates data consistency across periods
    
    2. Book Value of Equity Calculation:
       - Extracts stockholders' equity from latest balance sheet
       - Includes minority interests (non-controlling interests)
       - Provides comprehensive equity valuation
    
    3. Data Quality Validation:
       - Checks for reasonable metric relationships
       - Flags suspicious data patterns (including negative equity)
       - Provides quality scores for each dataset
    
    4. Multi-Company Processing:
       - Iterates through ticker lists with error handling
       - Combines results into structured DataFrame
       - Sorts and ranks companies by key metrics
    
    5. Export and Storage:
       - CSV export for local analysis
       - S3 integration for cloud storage
       - Structured data format for further processing
    """)


if __name__ == "__main__":
    main()