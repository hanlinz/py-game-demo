@echo off
chcp 65001
title Python项目启动器 - 循环版

:start
cls
echo ========================================
echo           Python项目启动器
echo ========================================

REM 切换到脚本所在目录
cd /d "%~dp0"

REM 检查虚拟环境是否存在
if not exist ".venv\Scripts\activate.bat" (
    echo 错误：虚拟环境不存在！
    echo.
    echo 请先创建虚拟环境：
    echo python -m venv .venv
    echo.
    pause
    exit /b 1
)

REM 检查Python是否可用
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误：Python未安装或未添加到环境变量！
    pause
    exit /b 1
)

echo 虚拟环境检测通过
echo 正在激活虚拟环境...
call .venv\Scripts\activate.bat

if errorlevel 1 (
    echo 错误：虚拟环境激活失败！
    pause
    exit /b 1
)

echo 虚拟环境激活成功
echo.

REM 显示使用说明
echo 使用说明：
echo "- 输入参数（例如：login）"
echo "- 输入 menu 显示菜单"
echo "- 输入 exit 或 quit 退出"
echo "- 输入 clear 或 cls 清屏"
echo "- 直接按回车重新执行上次命令"
echo.

setlocal enabledelayedexpansion

REM 初始化上次命令
if not defined last_command set last_command=login

:input_loop
set /p "user_input=请输入命令 [!last_command!]: "

REM 处理特殊命令
if "!user_input!"=="" set user_input=!last_command!
if /i "!user_input!"=="exit" goto :end
if /i "!user_input!"=="quit" goto :end
if /i "!user_input!"=="clear" (
    cls
    goto :input_loop
)
if /i "!user_input!"=="cls" (
    cls
    goto :input_loop
)
if /i "!user_input!"=="menu" (
    call :show_menu
    goto :input_loop
)

REM 保存命令
set last_command=!user_input!

echo.
echo 正在执行: python main.py !user_input!
echo.

REM 运行Python脚本
python main.py !user_input!

REM 检查执行结果
if errorlevel 1 (
    echo.
    echo 程序执行出错，退出代码: !errorlevel!
) else (
    echo.
    echo 程序执行完成
)

echo.
set /p "continue=是否继续执行？(Y/n): "
if /i "!continue!"=="n" (
    goto :end
) else (
    goto :input_loop
)

:end
echo.
echo 感谢使用！
pause
exit /b 0

:show_menu
echo.
echo ========== 快捷菜单 ==========
echo 1. login
echo 2. team
echo 3. keju
echo 4. 自定义参数
echo =============================
echo.

set /p "menu_choice=请选择 (1-4): "

if "!menu_choice!"=="1" set user_input=login
if "!menu_choice!"=="2" set user_input=team
if "!menu_choice!"=="3" set user_input=keju
if "!menu_choice!"=="4" (
    set /p "user_input=请输入自定义参数: "
)

goto :eof