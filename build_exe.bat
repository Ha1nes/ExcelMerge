@echo off
chcp 65001
:: 切换到脚本所在目录
cd /d "%~dp0"

echo ==========================================
echo 正在准备打包 ExcelMerger 工具...
echo ==========================================

:: 1. 检查并安装依赖
echo [1/2] 正在检查依赖库...
python -m pip install -r requirements.txt

:: 2. 执行打包
echo [2/2] 正在生成 EXE 文件...
python -m PyInstaller --onefile --name ExcelMerger excel_merger.py

echo ==========================================
if exist "dist\ExcelMerger.exe" (
    echo 打包成功！
    echo EXE 文件位置: %~dp0dist\ExcelMerger.exe
    echo 您可以将 dist 文件夹中的 ExcelMerger.exe 发送给用户。
) else (
    echo 打包失败，请检查上方的错误信息。
)
echo ==========================================
pause
