# MySQL JSON vs Regular Fields Performance Benchmark

This Django project benchmarks the performance differences between MySQL tables with regular fields versus JSON fields, including write and read operations with indexed queries.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Docker and Docker Compose
- Git

### One-Command Setup

```bash
# Clone the repository
git clone https://github.com/AakarSharma/benchmark-sql-json-field.git
cd benchmark-sql-json-field

# Run the setup script (automatically handles everything!)
./setup.sh  # On macOS/Linux
# OR
setup.bat   # On Windows
```

That's it! The setup script will:
- ✅ Check system requirements
- ✅ Create virtual environment
- ✅ Install dependencies
- ✅ Start MySQL container
- ✅ Set up database
- ✅ Run initial migrations

## 📊 Features

- **Write Performance Benchmarking**: Compares bulk insert performance between regular and JSON tables
- **Read Performance Benchmarking**: Tests indexed queries on both table types
- **JSON Functional Indexes**: Leverages MySQL 8+ JSON functional indexing capabilities
- **Comprehensive Results**: Logs all benchmark results to database for analysis
- **Configurable Tests**: Adjustable record counts and iteration numbers
- **Cross-Platform**: Works on macOS, Linux, and Windows

## 🔧 Manual Setup (Alternative)

If you prefer manual setup or the automated script doesn't work:

1. **Clone and setup virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Start MySQL container:**
   ```bash
   docker-compose up -d
   ```

3. **Wait for MySQL to be ready (about 30 seconds), then run migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

## 📈 Usage

### Basic Benchmark (10,000 records, 5 iterations)
```bash
python manage.py run_benchmarks
```

### Custom Benchmark (50,000 records, 10 iterations)
```bash
python manage.py run_benchmarks --records 50000 --iterations 10
```

### View Results
```bash
python analyze_results.py
```

### Or use Django shell:
```bash
python manage.py shell
```
```python
from benchmark_app.models import BenchmarkResult
from django.db.models import Avg

# Get average write performance
write_results = BenchmarkResult.objects.filter(test_type='write')
regular_writes = write_results.filter(table_type='regular').aggregate(
    avg_time=Avg('operation_time_ms'),
    avg_rate=Avg('records_per_second')
)
json_writes = write_results.filter(table_type='json').aggregate(
    avg_time=Avg('operation_time_ms'),
    avg_rate=Avg('records_per_second')
)

print(f"Regular table write: {regular_writes['avg_time']:.2f}ms avg")
print(f"JSON table write: {json_writes['avg_time']:.2f}ms avg")
```

## 🎯 What Gets Benchmarked

### Write Operations
- **Regular Table**: Bulk insert with individual fields (name, email, age, city, country, phone, address)
- **JSON Table**: Bulk insert with all data stored in a single JSON field

### Read Operations
- **Regular Table**: Indexed queries on name field
- **JSON Table**: Indexed queries on JSON field using functional indexes (MySQL 8+ feature)

### Indexes Created
- Regular table: Standard indexes on name, email, city
- JSON table: Functional indexes on JSON paths (data->'$.name', data->'$.email')

## 📊 Expected Results

Typically, you'll see:
- **Write Performance**: JSON tables may be slightly slower due to JSON validation and storage overhead
- **Read Performance**: With proper functional indexes, JSON table reads can be competitive with regular tables
- **Storage**: JSON tables may use more storage due to metadata overhead

## 🗄️ Database Schema

### RegularRecord Table
- Standard relational fields with traditional indexes
- Optimized for structured data queries

### JsonRecord Table
- Minimal structure with JSON field containing all data
- Functional indexes on JSON paths for performance

### BenchmarkResult Table
- Stores all benchmark results for analysis
- Includes timing, throughput, and metadata

## 🐛 Troubleshooting

1. **MySQL Connection Issues**: Ensure Docker container is running and port 3306 is accessible
2. **JSON Index Creation Fails**: Verify MySQL version is 8.0+ and has JSON support
3. **Performance Issues**: Increase record count for more meaningful benchmarks
4. **Setup Script Fails**: Check the manual setup instructions above

## 🔧 Customization

You can modify the benchmark by:
- Adjusting the test data generation in `generate_test_data()`
- Adding new benchmark types in the command
- Modifying the JSON structure for different use cases
- Adding more complex query patterns

## 📚 Documentation

- **[BENCHMARK_SUMMARY.md](BENCHMARK_SUMMARY.md)** - Detailed benchmark results and analysis
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - How to contribute to the project
- **[LICENSE](LICENSE)** - MIT License

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details on:
- Setting up development environment
- Code style guidelines
- Submitting pull requests
- Reporting issues

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Django team for the excellent web framework
- MySQL team for JSON field support and functional indexing
- Faker library for realistic test data generation

---

**Happy Benchmarking! 🚀**

If you find this project useful, please consider giving it a ⭐ on GitHub!
