@echo off
REM MySQL JSON vs Regular Fields Benchmark Setup Script for Windows
REM This script sets up the complete environment for running the benchmarks

echo 🚀 Setting up MySQL JSON vs Regular Fields Benchmark Environment
echo ================================================================

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not installed. Please install Docker Desktop first:
    echo    https://docs.docker.com/desktop/install/windows/
    pause
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose is not installed. Please install Docker Compose first:
    echo    https://docs.docker.com/compose/install/
    pause
    exit /b 1
)

REM Check if Python 3.8+ is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed. Please install Python 3.8+ first:
    echo    https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python detected

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️  Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo 📚 Installing Python dependencies...
pip install -r requirements.txt

REM Start MySQL container
echo 🐳 Starting MySQL container...
docker-compose up -d

REM Wait for MySQL to be ready
echo ⏳ Waiting for MySQL to be ready (this may take 30-60 seconds)...
timeout /t 30 /nobreak >nul

REM Check if MySQL is ready
echo 🔍 Checking MySQL connection...
set max_attempts=30
set attempt=1

:check_mysql
docker exec benchmark_mysql mysqladmin ping -h localhost -u root --silent >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ MySQL is ready!
    goto :mysql_ready
)

if %attempt% geq %max_attempts% (
    echo ❌ MySQL failed to start after %max_attempts% attempts
    echo    Check Docker logs: docker-compose logs mysql
    pause
    exit /b 1
)

echo    Attempt %attempt%/%max_attempts% - MySQL not ready yet, waiting...
timeout /t 10 /nobreak >nul
set /a attempt+=1
goto :check_mysql

:mysql_ready
REM Run Django migrations
echo 🗄️  Setting up database...
python manage.py migrate

echo.
echo 🎉 Setup completed successfully!
echo ================================================================
echo.
echo 📋 Next steps:
echo 1. Run benchmarks: python manage.py run_benchmarks
echo 2. Run custom benchmarks: python manage.py run_benchmarks --records 50000 --iterations 10
echo 3. Analyze results: python analyze_results.py
echo 4. View detailed results in BENCHMARK_SUMMARY.md
echo.
echo 🔧 Useful commands:
echo    - Stop MySQL: docker-compose down
echo    - View logs: docker-compose logs mysql
echo    - Restart: docker-compose restart
echo.
echo 📖 For more information, see README.md
echo.
pause
