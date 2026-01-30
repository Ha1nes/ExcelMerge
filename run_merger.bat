@echo off
chcp 65001
:: ==========================================
:: Excel 合并工具启动脚本
:: ==========================================

:: 1. 设置输入和输出文件夹路径 (可以是绝对路径，也可以是相对路径)
:: 示例: set INPUT_DIR=D:\MyData\ExcelFiles
set INPUT_DIR=test_data
set OUTPUT_DIR=output_results

:: 2. 设置每个文件的最大行数
set MAX_ROWS=1000000

echo ==========================================
echo 正在准备运行 Excel 合并工具...
echo 输入目录: %INPUT_DIR%
echo 输出目录: %OUTPUT_DIR%
echo 最大行数: %MAX_ROWS%
echo ==========================================

:: 检查输入目录是否存在
if not exist "%INPUT_DIR%" (
    echo [错误] 找不到输入目录: %INPUT_DIR%
    echo 请编辑此 bat 文件并设置正确的 INPUT_DIR 路径。
    pause
    exit
)

:: 运行程序
:: 注意：如果您已经打包成了 exe 文件，请确保 exe 文件名为 ExcelMerger.exe 并与此 bat 文件在同一目录
:: 或者将下面的命令修改为您的 exe 实际路径

if exist "ExcelMerger.exe" (
    echo 正在启动 ExcelMerger.exe ...
    ExcelMerger.exe --input "%INPUT_DIR%" --output "%OUTPUT_DIR%" --rows %MAX_ROWS%
) else (
    echo [提示] 未找到 ExcelMerger.exe，尝试使用 Python 运行源码...
    python excel_merger.py --input "%INPUT_DIR%" --output "%OUTPUT_DIR%" --rows %MAX_ROWS%
)

echo.
echo ==========================================
echo 程序运行结束
echo ==========================================
pause
