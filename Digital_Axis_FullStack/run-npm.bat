@echo off
REM Helper script to run npm commands with Node.js in PATH
set "PATH=%PATH%;C:\Program Files\nodejs"

if "%1"=="" (
    echo Usage: run-npm.bat [npm command]
    echo Example: run-npm.bat "run dev"
    echo Example: run-npm.bat "install"
    exit /b 1
)

cd /d "%~dp0"
call npm %*



