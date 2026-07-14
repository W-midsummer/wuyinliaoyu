@echo off
chcp 65001 >nul
title 五音疗愈系统 - 服务守护
echo ========================================
echo   五音疗愈系统 - 服务守护进程
echo ========================================
echo 提示: 关闭窗口即可停止所有服务
echo ========================================
cd /d "C:\Users\23200\WorkBuddy\2026-07-13-18-06-30\wuyin-healing"
"C:\Users\23200\AppData\Local\Programs\Python\Python313\python.exe" "run_services.py"
echo.
echo 守护进程已退出。
pause
