import logging
import json
import os
import psutil
import time
from datetime import datetime
import uuid
import traceback
from dotenv import load_dotenv
import asyncio

# Load environment variables from .env file
load_dotenv()

# Get container name from environment variable
container_name = os.getenv('CONTAINER_NAME', 'example-pipeline')

def configure_logging(container_name):
    # Add converter for timestamps
    logging.Formatter.converter = lambda *args: datetime.now().timetuple()
    logging.basicConfig(
        level=logging.INFO, 
        format='%(message)s'  # Only output the message without any prefixes
    )

def log_json(data):
    logging.info(json.dumps(data))

def log_info(session_id, container_name, message, status, endpoint=None):
    log_json({
        "session_id": session_id,
        "timestamp": datetime.now().isoformat(),
        "level": "INFO",
        "container_name": container_name,
        "endpoint": endpoint,
        "message": message,
        "status": status
    })

def log_error(session_id, container_name, message, error_details, endpoint=None):
    log_json({
        "session_id": session_id,
        "timestamp": datetime.now().isoformat(),
        "level": "ERROR",
        "container_name": container_name,
        "endpoint": endpoint,
        "message": message,
        "status": "FAILED",
        "error_details": error_details
    })

def log_metrics(session_id, container_name, endpoint, message, total_time, total_items, total_pages, average_time_per_page, metrics, size_mb):
    log_json({
        "session_id": session_id,
        "timestamp": datetime.now().isoformat(),
        "level": "METRIC",
        "container_name": container_name,
        "endpoint": endpoint,
        "message": message,
        "total_time": total_time,
        "total_items": total_items,
        "total_pages": total_pages,
        "average_time_per_page": average_time_per_page,
        **metrics,
        "size_mb": size_mb
    })

def get_directory_size(directory):
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(directory):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            if os.path.exists(fp):  # Check if file exists
                total_size += os.path.getsize(fp)
    return total_size / (1024 * 1024)  # Convert to MB

def log_file_size(file_path):
    file_size = os.path.getsize(file_path) / (1024 * 1024)  # Convert to MB
    return file_size

# Ensure logging is configured at the start
configure_logging(container_name)

async def calculate_metrics_async():
    process = psutil.Process(os.getpid())
    ram_usage_samples = []
    cpu_usage_samples = []

    try:
        while True:
            # Measure RAM and CPU usage
            ram_usage_samples.append(process.memory_info().rss / (1024 * 1024))
            cpu_usage_samples.append(psutil.cpu_percent(interval=None))

            # Sleep for 1 second before the next measurement
            await asyncio.sleep(1)
    except asyncio.CancelledError:
        if not ram_usage_samples or not cpu_usage_samples:
            return {
                "top_ram_usage_mb": 0,
                "average_ram_usage_mb": 0,
                "top_cpu_usage": 0,
                "average_cpu_usage": 0
               }

        # Calculate average RAM and CPU usage
        average_ram_usage_mb = sum(ram_usage_samples) / len(ram_usage_samples)
        average_cpu_usage = sum(cpu_usage_samples) / len(cpu_usage_samples)

        return {
            "top_ram_usage_mb": max(ram_usage_samples),
            "average_ram_usage_mb": average_ram_usage_mb,
            "top_cpu_usage": max(cpu_usage_samples),
            "average_cpu_usage": average_cpu_usage        
            }

def get_current_time():
    return datetime.now()

def calculate_duration(start_time):
    return (get_current_time() - start_time).total_seconds()
