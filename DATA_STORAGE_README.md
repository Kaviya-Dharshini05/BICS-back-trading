# Data Storage Guide

## Where Data is Stored

After downloading stock data from yfinance, it is saved in the **`data/`** directory in your project folder.

## Directory Structure

```
BICS/
├── data/                    # Data storage directory
│   ├── engineered_data.pkl # All data in pickle format (fast loading)
│   ├── metadata.json        # Dataset metadata and info
│   ├── csv/                 # CSV files (one per stock)
│   │   ├── AAPL_data.csv
│   │   ├── MSFT_data.csv
│   │   └── ...
│   └── parquet/             # Parquet files (efficient, optional)
│       ├── AAPL_data.parquet
│       └── ...
```

## Storage Formats

### 1. Pickle Format (`.pkl`)
- **Location**: `data/engineered_data.pkl`
- **Pros**: Fast loading, preserves DataFrames exactly
- **Cons**: Python-specific, not human-readable
- **Use when**: Quick loading for Python scripts

### 2. CSV Format (`.csv`)
- **Location**: `data/csv/{TICKER}_data.csv`
- **Pros**: Human-readable, can open in Excel
- **Cons**: Larger file size, slower loading
- **Use when**: Viewing data in Excel, sharing with others

### 3. Parquet Format (`.parquet`)
- **Location**: `data/parquet/{TICKER}_data.parquet`
- **Pros**: Efficient compression, fast for large datasets
- **Cons**: Requires pyarrow library
- **Use when**: Working with large datasets

### 4. Metadata (`.json`)
- **Location**: `data/metadata.json`
- **Contains**: Date ranges, column info, file sizes
- **Use when**: Checking what data you have

## How Data is Saved

Data is automatically saved when you run `data_acquisition.py`:

```bash
python data_acquisition.py
```

The script will:
1. Download stock data
2. Calculate indicators (SMA, RSI)
3. **Automatically save to disk** in multiple formats

## Loading Saved Data

### Load from Pickle (Recommended)
```python
from data_storage import load_data_pickle

# Load all stocks
data = load_data_pickle("engineered_data.pkl")

# Use the data
for ticker, df in data.items():
    print(f"{ticker}: {len(df)} rows")
```

### Load Single Stock from CSV
```python
from data_storage import load_data_csv

# Load one stock
aapl_data = load_data_csv("AAPL", "csv")
print(aapl_data.head())
```

### Load from Parquet
```python
from data_storage import load_data_parquet

# Load one stock
aapl_data = load_data_parquet("AAPL", "parquet")
print(aapl_data.head())
```

## Manual Data Management

### List All Saved Files
```python
from data_storage import list_saved_data

files = list_saved_data()
print(files)
```

### Save Data Manually
```python
from data_storage import save_data_pickle, save_data_csv, save_metadata

# After downloading data
engineered_data = engineer_features(raw_data)

# Save in different formats
save_data_pickle(engineered_data, "my_data.pkl")
save_data_csv(engineered_data, "csv")
save_metadata(engineered_data, "my_metadata.json")
```

## Data Location Summary

| Format | Location | File Size | Loading Speed |
|--------|----------|-----------|---------------|
| Pickle | `data/engineered_data.pkl` | Medium | ⚡ Fastest |
| CSV | `data/csv/{TICKER}_data.csv` | Largest | 🐌 Slowest |
| Parquet | `data/parquet/{TICKER}_data.parquet` | Smallest | ⚡ Fast |

## Benefits of Saving Data

1. **Avoid Re-downloading**: Don't need to download from yfinance every time
2. **Faster Testing**: Load from disk is much faster
3. **Offline Access**: Work without internet connection
4. **Data Backup**: Keep a copy of your processed data
5. **Share Data**: CSV files can be shared with others

## Example Workflow

```python
# Day 1: Download and save
from data_acquisition import download_stock_data, engineer_features
from data_storage import save_data_pickle
from config import STOCKS, START_DATE_STR, END_DATE_STR

raw_data = download_stock_data(STOCKS, START_DATE_STR, END_DATE_STR)
engineered_data = engineer_features(raw_data)
save_data_pickle(engineered_data)  # Save for later

# Day 2: Load saved data (no need to download again!)
from data_storage import load_data_pickle
from strategy import apply_strategy_to_all_stocks

engineered_data = load_data_pickle()  # Fast loading
strategy_data = apply_strategy_to_all_stocks(engineered_data)
```

## File Sizes (Approximate)

For 15 stocks, 5 years of daily data:
- **Pickle**: ~5-10 MB
- **CSV**: ~15-20 MB (all files combined)
- **Parquet**: ~2-5 MB (all files combined)

## Notes

- Data is saved automatically when running `data_acquisition.py`
- The `data/` directory is created automatically
- You can delete old data files to free up space
- CSV files can be opened in Excel for manual inspection

