#!/bin/bash

# MySQL JSON vs Regular Fields Benchmark Setup Script
# This script sets up the complete environment for running the benchmarks

set -e  # Exit on any error

echo "🚀 Setting up MySQL JSON vs Regular Fields Benchmark Environment"
echo "================================================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first:"
    echo "   https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first:"
    echo "   https://docs.docker.com/compose/install/"
    exit 1
fi

# Check if Python 3.8+ is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first:"
    echo "   https://www.python.org/downloads/"
    exit 1
fi

PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 8 ]); then
    echo "❌ Python 3.8+ is required. Current version: $PYTHON_VERSION"
    exit 1
fi

echo "✅ Python $PYTHON_VERSION detected"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📚 Installing Python dependencies..."
pip install -r requirements.txt

# Start MySQL container
echo "🐳 Starting MySQL container..."
docker-compose up -d

# Wait for MySQL to be ready
echo "⏳ Waiting for MySQL to be ready (this may take 30-60 seconds)..."
sleep 30

# Check if MySQL is ready
echo "🔍 Checking MySQL connection..."
max_attempts=30
attempt=1

while [ $attempt -le $max_attempts ]; do
    if docker exec benchmark_mysql mysqladmin ping -h localhost -u root --silent; then
        echo "✅ MySQL is ready!"
        break
    fi
    
    if [ $attempt -eq $max_attempts ]; then
        echo "❌ MySQL failed to start after $max_attempts attempts"
        echo "   Check Docker logs: docker-compose logs mysql"
        exit 1
    fi
    
    echo "   Attempt $attempt/$max_attempts - MySQL not ready yet, waiting..."
    sleep 10
    attempt=$((attempt + 1))
done

# Run Django migrations
echo "🗄️  Setting up database..."
python manage.py migrate

echo ""
echo "🎉 Setup completed successfully!"
echo "================================================================"
echo ""
echo "📋 Next steps:"
echo "1. Run benchmarks: python manage.py run_benchmarks"
echo "2. Run custom benchmarks: python manage.py run_benchmarks --records 50000 --iterations 10"
echo "3. Analyze results: python analyze_results.py"
echo "4. View detailed results in BENCHMARK_SUMMARY.md"
echo ""
echo "🔧 Useful commands:"
echo "   - Stop MySQL: docker-compose down"
echo "   - View logs: docker-compose logs mysql"
echo "   - Restart: docker-compose restart"
echo ""
echo "📖 For more information, see README.md"
echo ""
