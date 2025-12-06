"""
Data Storage Module
Handles saving and loading stock data to/from disk
"""
import pandas as pd
import pickle
import json
import os
from datetime import datetime
from pathlib import Path

# Create data directory if it doesn't exist
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

def save_data_pickle(data_dict, filename="engineered_data.pkl"):
    """
    Save data dictionary to pickle file
    
    Parameters:
    -----------
    data_dict : dict
        Dictionary of DataFrames (from engineer_features)
    filename : str
        Filename to save (will be saved in data/ directory)
    
    Returns:
    --------
    str
        Full path to saved file
    """
    filepath = DATA_DIR / filename
    
    with open(filepath, 'wb') as f:
        pickle.dump(data_dict, f)
    
    print(f"✓ Data saved to: {filepath}")
    return str(filepath)

def load_data_pickle(filename="engineered_data.pkl"):
    """
    Load data dictionary from pickle file
    
    Parameters:
    -----------
    filename : str
        Filename to load (from data/ directory)
    
    Returns:
    --------
    dict
        Dictionary of DataFrames
    """
    filepath = DATA_DIR / filename
    
    if not filepath.exists():
        raise FileNotFoundError(f"Data file not found: {filepath}")
    
    with open(filepath, 'rb') as f:
        data_dict = pickle.load(f)
    
    print(f"✓ Data loaded from: {filepath}")
    return data_dict

def save_data_csv(data_dict, subfolder="csv"):
    """
    Save each stock's data to separate CSV file
    
    Parameters:
    -----------
    data_dict : dict
        Dictionary of DataFrames
    subfolder : str
        Subfolder name within data/ directory
    
    Returns:
    --------
    list
        List of saved file paths
    """
    csv_dir = DATA_DIR / subfolder
    csv_dir.mkdir(exist_ok=True)
    
    saved_files = []
    
    for ticker, df in data_dict.items():
        filename = f"{ticker}_data.csv"
        filepath = csv_dir / filename
        
        # Reset index to include Date as a column
        df_to_save = df.reset_index()
        df_to_save.to_csv(filepath, index=False)
        
        saved_files.append(str(filepath))
        print(f"✓ Saved {ticker} to: {filepath}")
    
    return saved_files

def load_data_csv(ticker, subfolder="csv"):
    """
    Load a single stock's data from CSV
    
    Parameters:
    -----------
    ticker : str
        Stock ticker symbol
    subfolder : str
        Subfolder name within data/ directory
    
    Returns:
    --------
    pd.DataFrame
        Stock data DataFrame
    """
    csv_dir = DATA_DIR / subfolder
    filename = f"{ticker}_data.csv"
    filepath = csv_dir / filename
    
    if not filepath.exists():
        raise FileNotFoundError(f"CSV file not found: {filepath}")
    
    df = pd.read_csv(filepath, parse_dates=['Date'], index_col='Date')
    print(f"✓ Loaded {ticker} from: {filepath}")
    return df

def save_data_parquet(data_dict, subfolder="parquet"):
    """
    Save data to Parquet format (efficient for large datasets)
    
    Parameters:
    -----------
    data_dict : dict
        Dictionary of DataFrames
    subfolder : str
        Subfolder name within data/ directory
    
    Returns:
    --------
    list
        List of saved file paths
    """
    parquet_dir = DATA_DIR / subfolder
    parquet_dir.mkdir(exist_ok=True)
    
    saved_files = []
    
    for ticker, df in data_dict.items():
        filename = f"{ticker}_data.parquet"
        filepath = parquet_dir / filename
        
        df.to_parquet(filepath, index=True)
        
        saved_files.append(str(filepath))
        print(f"✓ Saved {ticker} to: {filepath}")
    
    return saved_files

def load_data_parquet(ticker, subfolder="parquet"):
    """
    Load data from Parquet format
    
    Parameters:
    -----------
    ticker : str
        Stock ticker symbol
    subfolder : str
        Subfolder name within data/ directory
    
    Returns:
    --------
    pd.DataFrame
        Stock data DataFrame
    """
    parquet_dir = DATA_DIR / subfolder
    filename = f"{ticker}_data.parquet"
    filepath = parquet_dir / filename
    
    if not filepath.exists():
        raise FileNotFoundError(f"Parquet file not found: {filepath}")
    
    df = pd.read_parquet(filepath)
    print(f"✓ Loaded {ticker} from: {filepath}")
    return df

def save_metadata(data_dict, filename="metadata.json"):
    """
    Save metadata about the dataset
    
    Parameters:
    -----------
    data_dict : dict
        Dictionary of DataFrames
    filename : str
        Metadata filename
    """
    metadata = {
        "saved_date": datetime.now().isoformat(),
        "total_stocks": len(data_dict),
        "tickers": list(data_dict.keys()),
        "date_ranges": {},
        "data_info": {}
    }
    
    for ticker, df in data_dict.items():
        metadata["date_ranges"][ticker] = {
            "start": str(df.index[0].date()),
            "end": str(df.index[-1].date()),
            "total_rows": len(df)
        }
        metadata["data_info"][ticker] = {
            "columns": list(df.columns),
            "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
        }
    
    filepath = DATA_DIR / filename
    
    with open(filepath, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"✓ Metadata saved to: {filepath}")
    return str(filepath)

def list_saved_data():
    """
    List all saved data files
    
    Returns:
    --------
    dict
        Dictionary with file listings
    """
    result = {
        "pickle_files": [],
        "csv_files": [],
        "parquet_files": [],
        "metadata_files": []
    }
    
    if not DATA_DIR.exists():
        return result
    
    # List pickle files
    for file in DATA_DIR.glob("*.pkl"):
        result["pickle_files"].append(str(file))
    
    # List CSV files
    csv_dir = DATA_DIR / "csv"
    if csv_dir.exists():
        for file in csv_dir.glob("*.csv"):
            result["csv_files"].append(str(file))
    
    # List parquet files
    parquet_dir = DATA_DIR / "parquet"
    if parquet_dir.exists():
        for file in parquet_dir.glob("*.parquet"):
            result["parquet_files"].append(str(file))
    
    # List metadata files
    for file in DATA_DIR.glob("*.json"):
        result["metadata_files"].append(str(file))
    
    return result

if __name__ == "__main__":
    # Example usage
    print("Data Storage Module")
    print("=" * 60)
    print(f"Data directory: {DATA_DIR.absolute()}")
    print("\nAvailable functions:")
    print("  - save_data_pickle() - Save as pickle (fast, Python-specific)")
    print("  - load_data_pickle() - Load from pickle")
    print("  - save_data_csv() - Save as CSV (human-readable)")
    print("  - load_data_csv() - Load from CSV")
    print("  - save_data_parquet() - Save as Parquet (efficient)")
    print("  - load_data_parquet() - Load from Parquet")
    print("  - save_metadata() - Save dataset metadata")
    print("  - list_saved_data() - List all saved files")
    print("\n" + "=" * 60)
    
    # List existing files
    files = list_saved_data()
    if any(files.values()):
        print("\nExisting saved data:")
        for file_type, file_list in files.items():
            if file_list:
                print(f"\n{file_type}:")
                for f in file_list:
                    print(f"  - {f}")
    else:
        print("\nNo saved data found. Run data_acquisition.py first.")

