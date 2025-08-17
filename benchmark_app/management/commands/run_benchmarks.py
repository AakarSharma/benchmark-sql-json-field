import time
import random
import string
from django.core.management.base import BaseCommand
from django.db import connection
from django.db.models import Q, Avg
from benchmark_app.models import RegularRecord, JsonRecord, BenchmarkResult
from faker import Faker


class Command(BaseCommand):
    help = 'Run MySQL performance benchmarks comparing regular fields vs JSON fields'

    def add_arguments(self, parser):
        parser.add_argument(
            '--records',
            type=int,
            default=10000,
            help='Number of records to create for benchmarking (default: 10000)'
        )
        parser.add_argument(
            '--iterations',
            type=int,
            default=5,
            help='Number of iterations for each benchmark (default: 5)'
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('Starting MySQL Performance Benchmark...')
        )
        
        record_count = options['records']
        iterations = options['iterations']
        
        # Initialize Faker for generating test data
        fake = Faker()
        
        # Create JSON indexes for MySQL 8+
        self.create_json_indexes()
        
        # Run benchmarks
        self.run_write_benchmarks(fake, record_count, iterations)
        self.run_read_benchmarks(record_count, iterations)
        
        # Display results
        self.display_results()
        
        self.stdout.write(
            self.style.SUCCESS('Benchmark completed!')
        )

    def create_json_indexes(self):
        """JSON functional indexes are created via Django migrations"""
        self.stdout.write('JSON functional indexes are created via Django migrations')

    def run_write_benchmarks(self, fake, record_count, iterations):
        """Run write performance benchmarks"""
        self.stdout.write(f'\nRunning WRITE benchmarks with {record_count} records...')
        
        # Clear existing data
        RegularRecord.objects.all().delete()
        JsonRecord.objects.all().delete()
        
        # Generate test data
        test_data = self.generate_test_data(fake, record_count)
        
        # Benchmark regular table writes
        for i in range(iterations):
            start_time = time.time()
            
            # Bulk create regular records
            regular_records = []
            for data in test_data:
                regular_records.append(RegularRecord(
                    name=data['name'],
                    email=data['email'],
                    age=data['age'],
                    city=data['city'],
                    country=data['country'],
                    phone=data['phone'],
                    address=data['address']
                ))
            
            RegularRecord.objects.bulk_create(regular_records, batch_size=1000)
            
            end_time = time.time()
            duration_ms = (end_time - start_time) * 1000
            records_per_sec = record_count / (duration_ms / 1000)
            
            # Save result
            BenchmarkResult.objects.create(
                test_name=f'bulk_write_regular_{i+1}',
                test_type='write',
                table_type='regular',
                record_count=record_count,
                operation_time_ms=duration_ms,
                records_per_second=records_per_sec
            )
            
            self.stdout.write(
                f'Regular table write {i+1}: {duration_ms:.2f}ms, '
                f'{records_per_sec:.2f} records/sec'
            )
            
            # Clear for next iteration
            RegularRecord.objects.all().delete()
        
        # Benchmark JSON table writes
        for i in range(iterations):
            start_time = time.time()
            
            # Bulk create JSON records
            json_records = []
            for data in test_data:
                json_records.append(JsonRecord(
                    name=data['name'],
                    data=data
                ))
            
            JsonRecord.objects.bulk_create(json_records, batch_size=1000)
            
            end_time = time.time()
            duration_ms = (end_time - start_time) * 1000
            records_per_sec = record_count / (duration_ms / 1000)
            
            # Save result
            BenchmarkResult.objects.create(
                test_name=f'bulk_write_json_{i+1}',
                test_type='write',
                table_type='json',
                record_count=record_count,
                operation_time_ms=duration_ms,
                records_per_second=records_per_sec
            )
            
            self.stdout.write(
                f'JSON table write {i+1}: {duration_ms:.2f}ms, '
                f'{records_per_sec:.2f} records/sec'
            )
            
            # Clear for next iteration
            JsonRecord.objects.all().delete()

    def run_read_benchmarks(self, record_count, iterations):
        """Run read performance benchmarks"""
        self.stdout.write(f'\nRunning READ benchmarks with {record_count} records...')
        
        # Generate and insert test data for reading
        fake = Faker()
        test_data = self.generate_test_data(fake, record_count)
        
        # Insert data for both tables
        regular_records = []
        json_records = []
        
        for data in test_data:
            regular_records.append(RegularRecord(
                name=data['name'],
                email=data['email'],
                age=data['age'],
                city=data['city'],
                country=data['country'],
                phone=data['phone'],
                address=data['address']
            ))
            
            json_records.append(JsonRecord(
                name=data['name'],
                data=data
            ))
        
        RegularRecord.objects.bulk_create(regular_records, batch_size=1000)
        JsonRecord.objects.bulk_create(json_records, batch_size=1000)
        
        # Benchmark regular table reads
        for i in range(iterations):
            # Test indexed field read
            start_time = time.time()
            sample_name = random.choice(test_data)['name']
            regular_results = list(RegularRecord.objects.filter(name=sample_name))
            end_time = time.time()
            
            duration_ms = (end_time - start_time) * 1000
            records_per_sec = len(regular_results) / (duration_ms / 1000) if duration_ms > 0 else 0
            
            BenchmarkResult.objects.create(
                test_name=f'indexed_read_regular_{i+1}',
                test_type='read',
                table_type='regular',
                record_count=len(regular_results),
                operation_time_ms=duration_ms,
                records_per_second=records_per_sec
            )
            
            self.stdout.write(
                f'Regular table indexed read {i+1}: {duration_ms:.2f}ms, '
                f'{len(regular_results)} records found'
            )
            
            # Test non-indexed field read (city field)
            start_time = time.time()
            sample_city = random.choice(test_data)['city']
            regular_city_results = list(RegularRecord.objects.filter(city=sample_city))
            end_time = time.time()
            
            duration_ms = (end_time - start_time) * 1000
            records_per_sec = len(regular_city_results) / (duration_ms / 1000) if duration_ms > 0 else 0
            
            BenchmarkResult.objects.create(
                test_name=f'non_indexed_read_regular_{i+1}',
                test_type='read',
                table_type='regular',
                record_count=len(regular_city_results),
                operation_time_ms=duration_ms,
                records_per_second=records_per_sec
            )
            
            self.stdout.write(
                f'Regular table non-indexed read {i+1}: {duration_ms:.2f}ms, '
                f'{len(regular_city_results)} records found'
            )
        
        # Benchmark JSON table reads
        for i in range(iterations):
            # Test JSON field read using Django ORM with functional indexes
            start_time = time.time()
            sample_name = random.choice(test_data)['name']
            
            # Use Django ORM to query JSON field - this will use the functional index
            json_results = list(JsonRecord.objects.filter(data__name=sample_name))
            
            end_time = time.time()
            
            duration_ms = (end_time - start_time) * 1000
            records_per_sec = len(json_results) / (duration_ms / 1000) if duration_ms > 0 else 0
            
            BenchmarkResult.objects.create(
                test_name=f'indexed_read_json_{i+1}',
                test_type='read',
                table_type='json',
                record_count=len(json_results),
                operation_time_ms=duration_ms,
                records_per_second=records_per_sec
            )
            
            self.stdout.write(
                f'JSON table indexed read {i+1}: {duration_ms:.2f}ms, '
                f'{len(json_results)} records found'
            )
            
            # Test non-indexed JSON field read (city field)
            start_time = time.time()
            sample_city = random.choice(test_data)['city']
            
            # Use Django ORM to query JSON field without functional index
            json_city_results = list(JsonRecord.objects.filter(data__city=sample_city))
            
            end_time = time.time()
            
            duration_ms = (end_time - start_time) * 1000
            records_per_sec = len(json_city_results) / (duration_ms / 1000) if duration_ms > 0 else 0
            
            BenchmarkResult.objects.create(
                test_name=f'non_indexed_read_json_{i+1}',
                test_type='read',
                table_type='json',
                record_count=len(json_city_results),
                operation_time_ms=duration_ms,
                records_per_second=records_per_sec
            )
            
            self.stdout.write(
                f'JSON table non-indexed read {i+1}: {duration_ms:.2f}ms, '
                f'{len(json_city_results)} records found'
            )

    def generate_test_data(self, fake, count):
        """Generate test data for benchmarking"""
        data = []
        for _ in range(count):
            data.append({
                'name': fake.name(),
                'email': fake.email(),
                'age': random.randint(18, 80),
                'city': fake.city(),
                'country': fake.country(),
                'phone': fake.phone_number(),
                'address': fake.address(),
                'company': fake.company(),
                'job': fake.job(),
                'bio': fake.text(max_nb_chars=200),
                'website': fake.url(),
                'social_media': {
                    'twitter': fake.user_name(),
                    'linkedin': fake.user_name(),
                    'github': fake.user_name()
                },
                'preferences': {
                    'theme': random.choice(['light', 'dark']),
                    'language': random.choice(['en', 'es', 'fr', 'de']),
                    'notifications': random.choice([True, False])
                }
            })
        return data

    def display_results(self):
        """Display benchmark results summary"""
        self.stdout.write('\n' + '='*60)
        self.stdout.write('BENCHMARK RESULTS SUMMARY')
        self.stdout.write('='*60)
        
        # Write performance
        write_results = BenchmarkResult.objects.filter(test_type='write')
        regular_writes = write_results.filter(table_type='regular')
        json_writes = write_results.filter(table_type='json')
        
        if regular_writes.exists() and json_writes.exists():
            avg_regular_write = regular_writes.aggregate(
                avg_time=Avg('operation_time_ms'),
                avg_rate=Avg('records_per_second')
            )
            avg_json_write = json_writes.aggregate(
                avg_time=Avg('operation_time_ms'),
                avg_rate=Avg('records_per_second')
            )
            
            self.stdout.write(f'\nWRITE PERFORMANCE:')
            self.stdout.write(f'Regular table: {avg_regular_write["avg_time"]:.2f}ms avg, '
                            f'{avg_regular_write["avg_rate"]:.2f} records/sec avg')
            self.stdout.write(f'JSON table: {avg_json_write["avg_time"]:.2f}ms avg, '
                            f'{avg_json_write["avg_rate"]:.2f} records/sec avg')
            
            if avg_regular_write["avg_time"] > 0:
                speedup = avg_regular_write["avg_time"] / avg_json_write["avg_time"]
                self.stdout.write(f'JSON table is {speedup:.2f}x {"faster" if speedup > 1 else "slower"} than regular table')
        
        # Read performance
        read_results = BenchmarkResult.objects.filter(test_type='read')
        regular_reads = read_results.filter(table_type='regular')
        json_reads = read_results.filter(table_type='json')
        
        if regular_reads.exists() and json_reads.exists():
            avg_regular_read = regular_reads.aggregate(
                avg_time=Avg('operation_time_ms'),
                avg_rate=Avg('records_per_second')
            )
            avg_json_read = json_reads.aggregate(
                avg_time=Avg('operation_time_ms'),
                avg_rate=Avg('records_per_second')
            )
            
            self.stdout.write(f'\nREAD PERFORMANCE:')
            self.stdout.write(f'Regular table: {avg_regular_read["avg_time"]:.2f}ms avg, '
                            f'{avg_regular_read["avg_rate"]:.2f} records/sec avg')
            self.stdout.write(f'JSON table: {avg_json_read["avg_time"]:.2f}ms avg, '
                            f'{avg_json_read["avg_rate"]:.2f} records/sec avg')
            
            if avg_regular_read["avg_time"] > 0:
                speedup = avg_regular_read["avg_time"] / avg_json_read["avg_time"]
                self.stdout.write(f'JSON table is {speedup:.2f}x {"faster" if speedup > 1 else "slower"} than regular table')
        
        self.stdout.write('\n' + '='*60)
