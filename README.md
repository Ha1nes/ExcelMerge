# Excel Data Merger Tool

这是一个用于批量合并和处理大量 Excel 文件的 Python 工具。

## 功能特点

*   **批量合并**: 支持递归查找指定目录下的所有 `.xlsx`、`.xls` 和 `.csv` 文件。
*   **智能识别**: 
    *   自动识别文件格式（Excel/CSV）。
    *   **CSV 增强**: 自动检测文件编码（UTF-8, GBK, Latin1 等）和分隔符（逗号、分号等），解决乱码问题。
*   **多格式输出**: 
    *   **Excel**: 自动分割成多个文件（避免行数限制）。
    *   **CSV**: 合并为一个大的 CSV 文件（`merged_total.csv`）。
    *   **SQLite**: 存储为数据库文件（`merged_data.db`），表名为 `all_data`。
*   **智能分割**: 自动将合并后的数据分割成多个 Excel 文件（默认每 100 万行一个文件），避免超过 Excel 行数限制。
*   **进度监控**: 实时显示处理进度条。
*   **错误处理**: 自动跳过损坏的文件并记录日志。
*   **内存优化**: 分块处理数据，避免内存溢出。

## 环境要求

*   Python 3.8+
*   依赖库: `pandas`, `openpyxl`, `xlrd`, `tqdm`, `SQLAlchemy`, `chardet`

## 安装

1.  安装依赖库:
    ```bash
    # 推荐使用 python -m pip 以避免路径问题
    python -m pip install -r requirements.txt
    ```

## 使用方法

### 运行源码

```bash
python excel_merger.py --input "D:\Input\Folder" --output "D:\Output\Folder" --rows 1000000
```

*   `--input`: 输入文件夹路径（默认当前目录）。
*   `--output`: 输出文件夹路径（默认 `output` 文件夹）。
*   `--rows`: 每个输出文件的最大行数（默认 1,000,000）。

### 打包成 EXE (Windows)

如果需要将程序提供给非技术用户使用，可以将其打包成独立的可执行文件。

1.  安装 `pyinstaller`:
    ```bash
    python -m pip install pyinstaller
    ```

2.  执行打包命令:
    
    **方法 A: 使用一键打包脚本 (推荐)**
    直接双击运行文件夹中的 `build_exe.bat` 文件。

    **方法 B: 手动命令行打包**
    请确保您已经进入了代码所在的目录：
    ```bash
    cd d:\02_Person\01_ExcelData\excel_merger_tool
    python -m PyInstaller --onefile --name ExcelMerger excel_merger.py
    ```

3.  打包完成后，在 `dist` 文件夹中会生成 `ExcelMerger.exe`。您可以将此文件发送给用户，用户无需安装 Python 即可运行。

    **用户使用方式**:
    用户可以在命令行运行，或者您也可以创建一个 `.bat` 批处理文件方便用户点击运行：
    
    `run_merger.bat` 内容示例:
    ```bat
    ExcelMerger.exe --input "C:\Data" --output "C:\Results"
    pause
    ```
