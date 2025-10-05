"""
Compatibility utilities for handling different pandas versions.
This module provides helper functions to handle API differences across pandas versions.
"""

import pandas as pd
import numpy as np
from packaging import version

def get_pandas_version():
    """Get the current pandas version."""
    return pd.__version__

def sort_dataframe_with_na(df, column, ascending=True, na_at_end=True):
    """
    Sort DataFrame with NA values, handling pandas version differences.
    
    Args:
        df: pandas DataFrame to sort
        column: Column name to sort by
        ascending: Sort in ascending order (default True)
        na_at_end: Place NA values at the end (default True)
    
    Returns:
        Sorted DataFrame
    """
    pandas_version = version.parse(pd.__version__)
    
    # pandas 1.1.0+ uses na_position parameter
    if pandas_version >= version.parse("1.1.0"):
        na_position = 'last' if na_at_end else 'first'
        return df.sort_values(column, ascending=ascending, na_position=na_position)
    else:
        # Older pandas versions - sort and handle NAs manually
        df_copy = df.copy()
        
        # Separate rows with and without NA values
        mask = df_copy[column].notna()
        df_with_values = df_copy[mask]
        df_with_na = df_copy[~mask]
        
        # Sort the non-NA values
        df_with_values = df_with_values.sort_values(column, ascending=ascending)
        
        # Combine based on na_at_end preference
        if na_at_end:
            return pd.concat([df_with_values, df_with_na], ignore_index=True)
        else:
            return pd.concat([df_with_na, df_with_values], ignore_index=True)

def check_pandas_compatibility():
    """
    Check pandas version compatibility and provide recommendations.
    
    Returns:
        dict: Compatibility information
    """
    pandas_version = version.parse(pd.__version__)
    numpy_version = version.parse(np.__version__)
    
    compatibility_info = {
        'pandas_version': pd.__version__,
        'numpy_version': np.__version__,
        'compatible': True,
        'warnings': [],
        'recommendations': []
    }
    
    # Check pandas version
    if pandas_version < version.parse("1.2.0"):
        compatibility_info['warnings'].append(
            f"Pandas version {pd.__version__} is older than recommended (1.2.0+)"
        )
        compatibility_info['recommendations'].append(
            "Consider upgrading pandas: pip install --upgrade pandas"
        )
    
    # Check numpy version
    if numpy_version < version.parse("1.19.0"):
        compatibility_info['warnings'].append(
            f"NumPy version {np.__version__} is older than recommended (1.19.0+)"
        )
        compatibility_info['recommendations'].append(
            "Consider upgrading numpy: pip install --upgrade numpy"
        )
    
    # Check for known compatibility issues
    if pandas_version >= version.parse("2.0.0"):
        compatibility_info['warnings'].append(
            "Using pandas 2.0+ - some minor API changes may affect functionality"
        )
    
    return compatibility_info

def safe_to_numeric(series, errors='coerce'):
    """
    Safely convert series to numeric, handling pandas version differences.
    
    Args:
        series: pandas Series to convert
        errors: How to handle conversion errors
    
    Returns:
        Converted Series
    """
    try:
        return pd.to_numeric(series, errors=errors)
    except Exception as e:
        # Fallback for older pandas versions
        return series.astype(float, errors='ignore')

def safe_fillna(df, method='ffill', limit=None):
    """
    Safely fill NA values, handling pandas version differences.
    
    Args:
        df: DataFrame or Series to fill
        method: Fill method ('ffill', 'bfill', etc.)
        limit: Maximum number of consecutive NAs to fill
    
    Returns:
        Filled DataFrame or Series
    """
    pandas_version = version.parse(pd.__version__)
    
    try:
        if pandas_version >= version.parse("1.4.0"):
            # Newer pandas versions
            if method == 'ffill':
                return df.fillna(method='ffill', limit=limit)
            elif method == 'bfill':
                return df.fillna(method='bfill', limit=limit)
            else:
                return df.fillna(method=method, limit=limit)
        else:
            # Older pandas versions
            return df.fillna(method=method, limit=limit)
    except Exception as e:
        # Ultimate fallback
        return df.fillna(0)

def print_compatibility_report():
    """Print a compatibility report for the current environment."""
    info = check_pandas_compatibility()
    
    print("=== Pandas/NumPy Compatibility Report ===")
    print(f"Pandas version: {info['pandas_version']}")
    print(f"NumPy version: {info['numpy_version']}")
    print(f"Compatible: {'✓' if info['compatible'] else '✗'}")
    
    if info['warnings']:
        print("\nWarnings:")
        for warning in info['warnings']:
            print(f"  ⚠️  {warning}")
    
    if info['recommendations']:
        print("\nRecommendations:")
        for rec in info['recommendations']:
            print(f"  💡 {rec}")
    
    print("\n" + "="*45)

if __name__ == "__main__":
    print_compatibility_report() 