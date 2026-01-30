import os
import glob
import pandas as pd
from tqdm import tqdm
import datetime
import argparse
import logging
import sqlite3
from sqlalchemy import create_engine
import chardet

# Configure logging
logging.basicConfig(
    filename='process_log.txt',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def setup_logger():
    # Also print to console
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    formatter = logging.Formatter('%(message)s')
    console.setFormatter(formatter)
    logging.getLogger('').addHandler(console)

def find_files(input_dir):
    """Recursively find all Excel and CSV files in the directory."""
    files = []
    # Search for .xlsx, .xls, and .csv files
    for ext in ['*.xlsx', '*.xls', '*.csv']:
        # Recursive search using glob
        path_pattern = os.path.join(input_dir, '**', ext)
        files.extend(glob.glob(path_pattern, recursive=True))
    return files

def detect_encoding(file_path):
    """Detect file encoding using chardet."""
    with open(file_path, 'rb') as f:
        # Read first 50KB for detection
        rawdata = f.read(50000)
    result = chardet.detect(rawdata)
    return result['encoding']

def read_file(file_path):
    """Smartly read Excel or CSV files."""
    ext = file_path.lower().split('.')[-1]
    
    if ext in ['xlsx', 'xls']:
        if ext == 'xls':
            return pd.read_excel(file_path, engine='xlrd')
        else:
            return pd.read_excel(file_path, engine='openpyxl')
            
    elif ext == 'csv':
        # 1. Try default encoding first
        try:
            # engine='python' allows auto-detection of separators
            return pd.read_csv(file_path, engine='python', sep=None)
        except (UnicodeDecodeError, pd.errors.ParserError):
            pass
            
        # 2. Try detected encoding
        try:
            encoding = detect_encoding(file_path)
            logging.info(f"Detected encoding for {os.path.basename(file_path)}: {encoding}")
            return pd.read_csv(file_path, encoding=encoding, engine='python', sep=None)
        except Exception:
            pass
            
        # 3. Fallback encodings
        encodings = ['utf-8', 'gbk', 'gb18030', 'latin1', 'cp1252']
        for enc in encodings:
            try:
                return pd.read_csv(file_path, encoding=enc, engine='python', sep=None)
            except Exception:
                continue
                
        raise ValueError(f"Could not read CSV file {file_path} with any common encoding.")
    
    else:
        raise ValueError(f"Unsupported file extension: {ext}")

def process_files(input_dir, output_dir, max_rows_per_file=1000000):
    """
    Reads Excel/CSV files, merges them, and splits output into chunks.
    Also outputs to CSV and SQLite.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        logging.info(f"Created output directory: {output_dir}")

    input_files = find_files(input_dir)
    total_files = len(input_files)
    logging.info(f"Found {total_files} files to process.")

    if total_files == 0:
        logging.warning("No Excel or CSV files found!")
        return

    # Initialize CSV and SQLite outputs
    csv_output_path = os.path.join(output_dir, "merged_total.csv")
    db_output_path = os.path.join(output_dir, "merged_data.db")
    
    # Remove existing files if they exist to start fresh
    if os.path.exists(csv_output_path):
        os.remove(csv_output_path)
        logging.info(f"Removed existing CSV file: {csv_output_path}")
    
    if os.path.exists(db_output_path):
        os.remove(db_output_path)
        logging.info(f"Removed existing DB file: {db_output_path}")

    # Create SQLAlchemy engine for SQLite
    db_engine = create_engine(f'sqlite:///{db_output_path}')
    
    buffer_df = pd.DataFrame()
    output_file_index = 1
    
    # Progress bar
    pbar = tqdm(total=total_files, desc="Processing Files", unit="file")
    
    processed_count = 0
    error_count = 0
    
    # Flag to check if we are writing the first chunk (for CSV header)
    is_first_write = True
    
    for file_path in input_files:
        try:
            # Smart Read
            df = read_file(file_path)

            # Skip empty files
            if df.empty:
                logging.info(f"Skipped empty file: {file_path}")
                pbar.update(1)
                continue
                
            # Append to buffer
            buffer_df = pd.concat([buffer_df, df], ignore_index=True)
            
            # Check if buffer exceeds limit
            while len(buffer_df) >= max_rows_per_file:
                # Slice the chunk
                save_chunk = buffer_df.iloc[:max_rows_per_file]
                remaining_chunk = buffer_df.iloc[max_rows_per_file:]
                
                # 1. Write to Excel file (Chunked)
                output_filename = os.path.join(output_dir, f"merged_data_{output_file_index}.xlsx")
                logging.info(f"Writing {len(save_chunk)} rows to {output_filename}...")
                save_chunk.to_excel(output_filename, index=False, engine='openpyxl')
                
                # 2. Write to CSV (Append)
                logging.info(f"Appending chunk to CSV: {csv_output_path}")
                save_chunk.to_csv(csv_output_path, mode='a', header=is_first_write, index=False, encoding='utf-8-sig')
                
                # 3. Write to SQLite (Append)
                logging.info(f"Appending chunk to SQLite: {db_output_path}")
                save_chunk.to_sql('all_data', db_engine, if_exists='append', index=False)
                
                output_file_index += 1
                buffer_df = remaining_chunk
                is_first_write = False
                
            processed_count += 1
            
        except Exception as e:
            error_count += 1
            logging.error(f"Error processing file {file_path}: {str(e)}")
            
        pbar.update(1)
        
    pbar.close()


    # Write remaining data
    files_generated = output_file_index - 1
    if not buffer_df.empty:
        files_generated += 1
        
        # 1. Write remaining to Excel
        output_filename = os.path.join(output_dir, f"merged_data_{files_generated}.xlsx")
        logging.info(f"Writing remaining {len(buffer_df)} rows to {output_filename}...")
        buffer_df.to_excel(output_filename, index=False, engine='openpyxl')
        
        # 2. Write remaining to CSV
        logging.info(f"Appending remaining rows to CSV: {csv_output_path}")
        buffer_df.to_csv(csv_output_path, mode='a', header=is_first_write, index=False, encoding='utf-8-sig')

        # 3. Write remaining to SQLite
        logging.info(f"Appending remaining rows to SQLite: {db_output_path}")
        buffer_df.to_sql('all_data', db_engine, if_exists='append', index=False)

    logging.info("-" * 30)
    logging.info("Processing Complete!")
    logging.info(f"Total files scanned: {total_files}")
    logging.info(f"Successfully processed: {processed_count}")
    logging.info(f"Errors encountered: {error_count}")
    logging.info(f"Output files generated: {files_generated} (Excel chunks)")
    logging.info(f"CSV Output: {csv_output_path}")
    logging.info(f"SQLite Output: {db_output_path}")
    logging.info(f"Check process_log.txt for details.")

def main():
    parser = argparse.ArgumentParser(description="Merge multiple Excel files into larger chunks.")
    parser.add_argument("--input", default=".", help="Directory containing input Excel files")
    parser.add_argument("--output", default="output", help="Directory to save merged files")
    parser.add_argument("--rows", type=int, default=1000000, help="Max rows per output file")
    
    args = parser.parse_args()
    
    setup_logger()
    
    print(f"Starting process...")
    print(f"Input Directory: {os.path.abspath(args.input)}")
    print(f"Output Directory: {os.path.abspath(args.output)}")
    print(f"Max Rows per File: {args.rows}")
    
    process_files(args.input, args.output, args.rows)
    
    input("Press Enter to exit...")

if __name__ == "__main__":
    main()
