@echo off
chcp 65001
title Python项目启动器 - 增强版

echo ========================================
echo           Python项目启动器
echo ========================================

REM 切换到脚本所在目录
cd /d "%~dp0"

REM 检查虚拟环境是否存在
if not exist ".venv\Scripts\activate.bat" (
    echo ❌ 错误：虚拟环境不存在！
    echo.
    echo 请先创建虚拟环境：
    echo python -m venv venv
    echo.
    pause
    exit /b 1
)

REM 检查Python是否可用
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：Python未安装或未添加到环境变量！
    pause
    exit /b 1
)

echo ✅ 虚拟环境检测通过
echo 正在激活虚拟环境...
call .venv\Scripts\activate.bat

if errorlevel 1 (
    echo ❌ 错误：虚拟环境激活失败！
    pause
    exit /b 1
)

echo ✅ 虚拟环境激活成功
echo 正在运行主程序...
echo.

REM 运行Python脚本
python build.py

REM 检查Python脚本执行结果
if errorlevel 1 (
    echo.
    echo ❌ 程序执行出错，退出代码: %errorlevel%
) else (
    echo.
    echo ✅ 程序执行完成
)

pause