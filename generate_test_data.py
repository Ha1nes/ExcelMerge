import pandas as pd
import os

os.makedirs('test_data', exist_ok=True)

# Create 3 Excel files
data = {'Col1': range(10), 'Col2': ['Excel']*10}
df = pd.DataFrame(data)

for i in range(3):
    df.to_excel(f'test_data/file_{i}.xlsx', index=False)
    print(f"Created test_data/file_{i}.xlsx")

# Create 2 CSV files with different encodings
csv_data = {'Col1': range(10, 20), 'Col2': ['CSV_UTF8']*10}
df_csv = pd.DataFrame(csv_data)
df_csv.to_csv('test_data/data_utf8.csv', index=False, encoding='utf-8')
print("Created test_data/data_utf8.csv")

csv_data_gbk = {'Col1': range(20, 30), 'Col2': ['CSV_GBK']*10}
df_csv_gbk = pd.DataFrame(csv_data_gbk)
df_csv_gbk.to_csv('test_data/data_gbk.csv', index=False, encoding='gbk')
print("Created test_data/data_gbk.csv")
