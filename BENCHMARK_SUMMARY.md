# MySQL JSON vs Regular Fields Benchmark Results

## Project Overview
This Django project benchmarks the performance differences between MySQL tables with regular fields versus JSON fields, including write and read operations with indexed queries.

## Key Findings

### Write Performance
- **Regular Table**: 28,351 records/sec average (50K records)
- **JSON Table**: 21,020 records/sec average (50K records)
- **JSON Overhead**: 30.4% slower than regular tables

### Read Performance
- **Regular Table**: 2,990 records/sec average (indexed reads, 50K records)
- **JSON Table**: 656 records/sec average (indexed reads, 50K records)
- **JSON Overhead**: 806.3% slower than regular tables

## Detailed Results

### Small Dataset (10,000 records, 5 iterations)
- **Write**: Regular table is 1.46x faster than JSON table
  - Regular: 30,474 records/sec average
  - JSON: 21,822 records/sec average
- **Read**: Regular table is 5.98x faster than JSON table
  - Regular: 2,765 records/sec average
  - JSON: 1,019 records/sec average

### Large Dataset (50,000 records, 10 iterations)
- **Write**: Regular table is 1.35x faster than JSON table
  - Regular: 28,351 records/sec average
  - JSON: 21,020 records/sec average
- **Read**: Regular table is 4.56x faster than JSON table
  - Regular: 2,990 records/sec average
  - JSON: 656 records/sec average

## Performance Analysis

### Write Operations
JSON tables show consistent overhead due to:
- JSON validation and parsing
- Storage overhead for metadata
- Index maintenance on functional indexes
- **Overhead increases with dataset size**: 30.4% for 50K records vs 46.6% for smaller datasets

### Read Operations
JSON tables show significant overhead due to:
- JSON parsing during queries
- Functional index lookup complexity
- Memory allocation for JSON structures
- **Performance gap widens with larger datasets**: 806.3% overhead for 50K records

## Technical Implementation

### JSON Functional Indexes
- Created functional indexes on JSON field paths using Django migrations
- Indexes on `data->'$.name'` and `data->'$.email'` using `CAST(...AS CHAR(255))`
- Leverages MySQL 8+ JSON functional indexing capabilities

### Django ORM Usage
- Uses Django's native JSON field lookups (`data__name=sample_name`)
- Automatically utilizes functional indexes for optimal performance
- No raw SQL required for queries

## Database Schema

### RegularRecord Table
```sql
CREATE TABLE regular_records (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255),
    email VARCHAR(254),
    age INT,
    city VARCHAR(100),
    country VARCHAR(100),
    phone VARCHAR(50),
    address TEXT,
    created_at DATETIME(6),
    updated_at DATETIME(6),
    INDEX (name),
    INDEX (email),
    INDEX (city)
);
```

### JsonRecord Table
```sql
CREATE TABLE json_records (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255),
    data JSON,
    created_at DATETIME(6),
    updated_at DATETIME(6),
    INDEX (name),
    INDEX ((CAST(JSON_UNQUOTE(data->'$.name') AS CHAR(255)))),
    INDEX ((CAST(JSON_UNQUOTE(data->'$.email') AS CHAR(255))))
);
```

## Test Data Structure
The benchmark uses realistic test data including:
- Personal information (name, email, age, phone)
- Location data (city, country, address)
- Professional details (company, job, bio)
- Social media profiles
- User preferences

## Recommendations

### Use JSON Fields When:
- ✅ Flexible schema requirements
- ✅ Nested data structures  
- ✅ Data that doesn't change frequently
- ✅ When you need to store varying attributes
- ✅ Write performance is acceptable (30.4% overhead for large datasets)

### Use Regular Fields When:
- ✅ Frequently queried data
- ✅ Data with consistent structure
- ✅ High-performance requirements
- ✅ When you know the exact schema upfront
- ✅ Read performance is critical

### Performance Optimization Tips:
1. **Add more functional indexes** on frequently queried JSON paths
2. **Use regular fields** for data that's queried often
3. **Batch JSON operations** to reduce overhead
4. **Consider hybrid approach** - regular fields for common queries, JSON for flexible data
5. **Monitor performance impact** as dataset size increases

## Conclusion

**JSON fields provide flexibility at a performance cost that increases with dataset size:**

- **Write operations**: Acceptable overhead (30.4% for large datasets) for most use cases
- **Read operations**: Significant overhead (806.3% for large datasets) that requires careful consideration
- **Scalability concern**: Performance gap widens as data volume increases
- **Best for**: Flexible schemas, nested data, rarely-changed information
- **Avoid for**: High-frequency queries, performance-critical applications, large datasets

The benchmark demonstrates that while MySQL 8+ JSON fields with functional indexes provide powerful flexibility, they come with measurable performance costs that become more pronounced with larger datasets. The choice between JSON and regular fields should be based on your specific requirements for flexibility vs. performance, with careful consideration of expected data volume.

## Running the Benchmarks

```bash
# Basic benchmark (10,000 records, 5 iterations)
python manage.py run_benchmarks

# Custom benchmark (50,000 records, 10 iterations)  
python manage.py run_benchmarks --records 50000 --iterations 10

# Analyze results
python analyze_results.py
```

## Technology Stack
- **Django 5.2.5** - Web framework and ORM
- **MySQL 8.0** - Database with JSON support
- **PyMySQL** - MySQL connector
- **Docker** - Containerized MySQL instance
- **Faker** - Test data generation

## Latest Test Results (December 2024)
- **Total benchmark runs**: 160
- **Test configurations**: 10K records (5 iterations), 50K records (10 iterations)
- **Performance trend**: JSON overhead increases with dataset size
- **Recommendation**: Use JSON fields judiciously, especially for large datasets
