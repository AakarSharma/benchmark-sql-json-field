from django.db import models
import json


class RegularRecord(models.Model):
    """Model with regular fields for benchmarking without JSON"""
    name = models.CharField(max_length=255)
    email = models.EmailField()
    age = models.IntegerField()
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    phone = models.CharField(max_length=50)
    address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'regular_records'
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['email']),
            models.Index(fields=['city']),
        ]


class JsonRecord(models.Model):
    """Model with JSON field for benchmarking JSON performance"""
    name = models.CharField(max_length=255)
    data = models.JSONField()  # Store all data as JSON
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'json_records'
        indexes = [
            models.Index(fields=['name']),
            # JSON functional indexes will be created via migration
        ]


class BenchmarkResult(models.Model):
    """Model to store benchmark results"""
    test_name = models.CharField(max_length=255)
    test_type = models.CharField(max_length=50)  # 'write' or 'read'
    table_type = models.CharField(max_length=50)  # 'regular' or 'json'
    record_count = models.IntegerField()
    operation_time_ms = models.FloatField()
    records_per_second = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'benchmark_results'
        indexes = [
            models.Index(fields=['test_name', 'test_type']),
            models.Index(fields=['table_type', 'test_type']),
        ]
