#!/usr/bin/env python3
"""
Benchmark Results Analyzer
Analyzes and visualizes the MySQL JSON vs Regular fields benchmark results
"""

import os
import sys
import django
from django.db.models import Avg, Count
from collections import defaultdict

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'benchmark_project.settings')
django.setup()

from benchmark_app.models import BenchmarkResult


def analyze_results():
    """Analyze all benchmark results and display comprehensive statistics"""
    
    print("=" * 80)
    print("MYSQL JSON vs REGULAR FIELDS BENCHMARK ANALYSIS")
    print("=" * 80)
    
    # Get all results
    all_results = BenchmarkResult.objects.all()
    
    if not all_results.exists():
        print("No benchmark results found. Run benchmarks first.")
        return
    
    # Group by test type and table type
    results_by_type = defaultdict(list)
    for result in all_results:
        key = (result.test_type, result.table_type)
        results_by_type[key].append(result)
    
    # Analyze write performance
    print("\n📊 WRITE PERFORMANCE ANALYSIS")
    print("-" * 50)
    
    write_results = {k: v for k, v in results_by_type.items() if k[0] == 'write'}
    
    for (test_type, table_type), results in write_results.items():
        avg_time = sum(r.operation_time_ms for r in results) / len(results)
        avg_rate = sum(r.records_per_second for r in results) / len(results)
        record_count = results[0].record_count if results else 0
        
        print(f"{table_type.title()} Table ({record_count:,} records):")
        print(f"  Average Time: {avg_time:.2f}ms")
        print(f"  Average Rate: {avg_rate:,.2f} records/sec")
        print()
    
    # Analyze read performance
    print("📊 READ PERFORMANCE ANALYSIS")
    print("-" * 50)
    
    read_results = {k: v for k, v in results_by_type.items() if k[0] == 'read'}
    
    # Separate indexed vs non-indexed reads
    indexed_reads = {}
    non_indexed_reads = {}
    
    for (test_type, table_type), results in read_results.items():
        for result in results:
            if 'indexed_read' in result.test_name:
                key = (table_type, 'indexed')
                if key not in indexed_reads:
                    indexed_reads[key] = []
                indexed_reads[key].append(result)
            elif 'non_indexed_read' in result.test_name:
                key = (table_type, 'non_indexed')
                if key not in non_indexed_reads:
                    non_indexed_reads[key] = []
                non_indexed_reads[key].append(result)
    
    # Display indexed reads
    print("Indexed Reads:")
    for (table_type, index_type), results in indexed_reads.items():
        avg_time = sum(r.operation_time_ms for r in results) / len(results)
        avg_rate = sum(r.records_per_second for r in results) / len(results)
        avg_records_found = sum(r.record_count for r in results) / len(results)
        
        print(f"  {table_type.title()} Table:")
        print(f"    Average Time: {avg_time:.2f}ms")
        print(f"    Average Rate: {avg_rate:,.2f} records/sec")
        print(f"    Average Records Found: {avg_records_found:.1f}")
    
    print("\nNon-Indexed Reads:")
    for (table_type, index_type), results in non_indexed_reads.items():
        avg_time = sum(r.operation_time_ms for r in results) / len(results)
        avg_rate = sum(r.records_per_second for r in results) / len(results)
        avg_records_found = sum(r.record_count for r in results) / len(results)
        
        print(f"  {table_type.title()} Table:")
        print(f"    Average Time: {avg_time:.2f}ms")
        print(f"    Average Rate: {avg_rate:,.2f} records/sec")
        print(f"    Average Records Found: {avg_records_found:.1f}")
    
    print()
    
    # Performance comparison
    print("🔍 PERFORMANCE COMPARISON")
    print("-" * 50)
    
    # Write comparison
    regular_writes = [r for r in all_results if r.test_type == 'write' and r.table_type == 'regular']
    json_writes = [r for r in all_results if r.test_type == 'write' and r.table_type == 'json']
    
    if regular_writes and json_writes:
        avg_regular_write = sum(r.operation_time_ms for r in regular_writes) / len(regular_writes)
        avg_json_write = sum(r.operation_time_ms for r in json_writes) / len(json_writes)
        
        write_speedup = avg_regular_write / avg_json_write
        print(f"Write Performance:")
        print(f"  Regular table is {write_speedup:.2f}x {'faster' if write_speedup > 1 else 'slower'} than JSON table")
        print(f"  JSON table overhead: {((avg_json_write - avg_regular_write) / avg_regular_write * 100):.1f}%")
    
    # Read comparison - separate indexed vs non-indexed
    regular_indexed_reads = [r for r in all_results if r.test_type == 'read' and r.table_type == 'regular' and 'indexed_read' in r.test_name]
    json_indexed_reads = [r for r in all_results if r.test_type == 'read' and r.table_type == 'json' and 'indexed_read' in r.test_name]
    
    regular_non_indexed_reads = [r for r in all_results if r.test_type == 'read' and r.table_type == 'regular' and 'non_indexed_read' in r.test_name]
    json_non_indexed_reads = [r for r in all_results if r.test_type == 'read' and r.table_type == 'json' and 'non_indexed_read' in r.test_name]
    
    if regular_indexed_reads and json_indexed_reads:
        avg_regular_indexed = sum(r.operation_time_ms for r in regular_indexed_reads) / len(regular_indexed_reads)
        avg_json_indexed = sum(r.operation_time_ms for r in json_indexed_reads) / len(json_indexed_reads)
        
        indexed_speedup = avg_regular_indexed / avg_json_indexed
        print(f"\nIndexed Read Performance:")
        print(f"  Regular table is {indexed_speedup:.2f}x {'faster' if indexed_speedup > 1 else 'slower'} than JSON table")
        print(f"  JSON table overhead: {((avg_json_indexed - avg_regular_indexed) / avg_regular_indexed * 100):.1f}%")
    
    if regular_non_indexed_reads and json_non_indexed_reads:
        avg_regular_non_indexed = sum(r.operation_time_ms for r in regular_non_indexed_reads) / len(regular_non_indexed_reads)
        avg_json_non_indexed = sum(r.operation_time_ms for r in json_non_indexed_reads) / len(json_non_indexed_reads)
        
        non_indexed_speedup = avg_regular_non_indexed / avg_json_non_indexed
        print(f"\nNon-Indexed Read Performance:")
        print(f"  Regular table is {non_indexed_speedup:.2f}x {'faster' if non_indexed_speedup > 1 else 'slower'} than JSON table")
        print(f"  JSON table overhead: {((avg_json_non_indexed - avg_regular_non_indexed) / avg_regular_non_indexed * 100):.1f}%")
    
    # Test summary
    print(f"\n📈 TEST SUMMARY")
    print("-" * 50)
    print(f"Total benchmark runs: {all_results.count()}")
    print(f"Unique test names: {all_results.values('test_name').distinct().count()}")
    print(f"Record counts tested: {list(all_results.values_list('record_count', flat=True).distinct())}")
    
    # Recommendations
    print(f"\n💡 RECOMMENDATIONS")
    print("-" * 50)
    
    if regular_writes and json_writes:
        avg_regular_write = sum(r.operation_time_ms for r in regular_writes) / len(regular_writes)
        avg_json_write = sum(r.operation_time_ms for r in json_writes) / len(json_writes)
        
        if avg_json_write > avg_regular_write * 1.5:
            print("⚠️  JSON table writes are significantly slower. Consider:")
            print("   - Using regular fields for frequently updated data")
            print("   - Batching JSON updates")
            print("   - Using JSON only for rarely-changed data")
        else:
            print("✅ JSON table write performance is acceptable")
    
    if regular_indexed_reads and json_indexed_reads:
        avg_regular_indexed = sum(r.operation_time_ms for r in regular_indexed_reads) / len(regular_indexed_reads)
        avg_json_indexed = sum(r.operation_time_ms for r in json_indexed_reads) / len(json_indexed_reads)
        
        if avg_json_indexed > avg_regular_indexed * 2:
            print("⚠️  JSON table indexed reads are significantly slower. Consider:")
            print("   - Adding more functional indexes on JSON paths")
            print("   - Using regular fields for frequently queried data")
            print("   - Optimizing JSON query patterns")
        else:
            print("✅ JSON table indexed read performance is acceptable")
    
    if regular_non_indexed_reads and json_non_indexed_reads:
        avg_regular_non_indexed = sum(r.operation_time_ms for r in regular_non_indexed_reads) / len(regular_non_indexed_reads)
        avg_json_non_indexed = sum(r.operation_time_ms for r in json_non_indexed_reads) / len(json_non_indexed_reads)
        
        if avg_json_non_indexed > avg_regular_non_indexed * 2:
            print("⚠️  JSON table non-indexed reads are significantly slower. Consider:")
            print("   - Adding functional indexes on frequently queried JSON paths")
            print("   - Using regular fields for frequently queried data")
            print("   - Optimizing JSON query patterns")
        else:
            print("✅ JSON table non-indexed read performance is acceptable")
    
    print(f"\nJSON fields are best for:")
    print("   - Flexible schema requirements")
    print("   - Nested data structures")
    print("   - Data that doesn't change frequently")
    print("   - When you need to store varying attributes")
    
    print(f"\nRegular fields are best for:")
    print("   - Frequently queried data")
    print("   - Data with consistent structure")
    print("   - High-performance requirements")
    print("   - When you know the exact schema upfront")


if __name__ == '__main__':
    analyze_results()
