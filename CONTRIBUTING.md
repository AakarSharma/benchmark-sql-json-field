# Contributing to MySQL JSON vs Regular Fields Benchmark

Thank you for your interest in contributing to this project! This document provides guidelines and information for contributors.

## Table of Contents

- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Running Tests](#running-tests)
- [Code Style](#code-style)
- [Submitting Changes](#submitting-changes)
- [Benchmark Guidelines](#benchmark-guidelines)
- [Reporting Issues](#reporting-issues)

## Getting Started

### Prerequisites

- Python 3.8+
- Docker and Docker Compose
- Git

### Quick Setup

1. **Fork the repository** on GitHub
2. **Clone your fork**:
   ```bash
   git clone git@github.com:YOUR_USERNAME/benchmark-sql-json-field.git
   cd benchmark-sql-json-field
   ```
3. **Run the setup script**:
   ```bash
   # On macOS/Linux:
   ./setup.sh
   
   # On Windows:
   setup.bat
   ```

## Development Setup

### Manual Setup (Alternative to setup scripts)

1. **Create virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Start MySQL**:
   ```bash
   docker-compose up -d
   ```

4. **Wait for MySQL** (about 30-60 seconds), then run migrations:
   ```bash
   python manage.py migrate
   ```

### Development Dependencies

If you want to contribute to the codebase, you may want to install additional development dependencies:

```bash
pip install black flake8 mypy pytest
```

## Running Tests

### Basic Tests

```bash
# Run Django tests
python manage.py test

# Run specific test file
python manage.py test benchmark_app.tests
```

### Benchmark Tests

```bash
# Run basic benchmark
python manage.py run_benchmarks

# Run custom benchmark
python manage.py run_benchmarks --records 50000 --iterations 10

# Analyze results
python analyze_results.py
```

## Code Style

### Python

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guidelines
- Use type hints where appropriate
- Keep functions focused and under 50 lines when possible
- Add docstrings for all public functions and classes

### Django

- Follow Django best practices and conventions
- Use Django's built-in features when possible
- Keep models simple and focused
- Use migrations for database changes

### Example Code Style

```python
from typing import List, Dict, Any
from django.db import models


class ExampleModel(models.Model):
    """Example model demonstrating proper code style."""
    
    name = models.CharField(max_length=255, help_text="The name of the item")
    data = models.JSONField(default=dict, help_text="Additional data")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'example_table'
        indexes = [
            models.Index(fields=['name']),
        ]
    
    def get_formatted_data(self) -> Dict[str, Any]:
        """Return formatted data for display."""
        return {
            'name': self.name,
            'data': self.data,
            'created': self.created_at.isoformat()
        }
```

## Submitting Changes

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

### 2. Make Your Changes

- Write clear, focused commits
- Test your changes thoroughly
- Update documentation if needed

### 3. Commit Your Changes

```bash
git add .
git commit -m "Add feature: brief description of changes

- Detailed bullet point about what was added
- Another bullet point if needed

Fixes #123"
```

### 4. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a pull request on GitHub with:
- Clear title describing the change
- Detailed description of what was changed and why
- Any relevant issue numbers
- Screenshots if UI changes were made

## Benchmark Guidelines

### Adding New Benchmark Types

1. **Extend the models** in `benchmark_app/models.py` if needed
2. **Add benchmark logic** in `run_benchmarks.py`
3. **Update analysis** in `analyze_results.py`
4. **Document** in `README.md` and `BENCHMARK_SUMMARY.md`

### Benchmark Best Practices

- **Consistent testing**: Use the same data generation for fair comparison
- **Multiple iterations**: Run benchmarks multiple times to account for variance
- **Clear metrics**: Measure both time and throughput
- **Documentation**: Explain what each benchmark measures

### Example Benchmark Addition

```python
def run_custom_benchmark(self, fake, record_count, iterations):
    """Run custom benchmark comparing specific operations."""
    self.stdout.write(f'\nRunning CUSTOM benchmarks with {record_count} records...')
    
    for i in range(iterations):
        start_time = time.time()
        
        # Your custom benchmark logic here
        # ...
        
        end_time = time.time()
        duration_ms = (end_time - start_time) * 1000
        
        # Save results
        BenchmarkResult.objects.create(
            test_name=f'custom_benchmark_{i+1}',
            test_type='custom',
            table_type='both',  # or 'regular', 'json'
            record_count=record_count,
            operation_time_ms=duration_ms,
            records_per_second=record_count / (duration_ms / 1000)
        )
```

## Reporting Issues

### Before Reporting

1. **Check existing issues** to see if your problem is already reported
2. **Search the documentation** for solutions
3. **Try the latest version** from the main branch

### Issue Template

When reporting an issue, please include:

```
**Environment:**
- OS: [e.g., macOS 12.0, Windows 10, Ubuntu 20.04]
- Python version: [e.g., 3.9.7]
- Django version: [e.g., 5.2.5]
- MySQL version: [e.g., 8.0.33]

**Description:**
[Clear description of the problem]

**Steps to Reproduce:**
1. [Step 1]
2. [Step 2]
3. [Step 3]

**Expected Behavior:**
[What you expected to happen]

**Actual Behavior:**
[What actually happened]

**Additional Information:**
[Any other context, logs, screenshots, etc.]
```

## Getting Help

- **Documentation**: Check `README.md` and `BENCHMARK_SUMMARY.md`
- **Issues**: Search and create issues on GitHub
- **Discussions**: Use GitHub Discussions for questions and ideas

## License

By contributing to this project, you agree that your contributions will be licensed under the same license as the project (MIT License).

Thank you for contributing! 🚀
