import os
import importlib
import json
import traceback
import uuid
import asyncio
import aiohttp
from dotenv import load_dotenv
from utils import (
    configure_logging,
    log_info,
    log_error,
    log_metrics,
    calculate_metrics_async,
    get_current_time,
    calculate_duration,
    get_directory_size
)

# Load environment variables from .env file
load_dotenv()

# Get container name from environment variable
container_name = os.getenv('CONTAINER_NAME', 'example-pipeline')

# Configure logging
configure_logging(container_name)

# Define the output directory
output_directory = os.getenv('OUTPUT_DIRECTORY', '/mnt/pipeline/example')

# Ensure the output directory exists
os.makedirs(output_directory, exist_ok=True)

def load_config():
    with open('config/config.json') as config_file:
        return json.load(config_file)

async def run_endpoints(config, session_id):
    for endpoint in config.get("endpoints", []):
        module_name = f"endpoints.{endpoint}"
        try:
            module = importlib.import_module(module_name)
            log_info(session_id, container_name, "Running endpoint", "RUNNING", endpoint)
            await module.main(output_directory, session_id)
            log_info(session_id, container_name, "Endpoint completed successfully", "SUCCESSFUL", endpoint)
        except ImportError as e:
            log_error(session_id, container_name, "Error importing endpoint", str(e), endpoint)
            raise  # Re-raise to stop execution
        except Exception as e:
            log_error(session_id, container_name, "Error running endpoint", traceback.format_exc(), endpoint)
            raise  # Re-raise to stop execution

async def main():
    session_id = str(uuid.uuid4())
    error_occurred = False
    start_time = get_current_time()

    # Start collecting metrics asynchronously
    metrics_task = asyncio.create_task(calculate_metrics_async())

    try:
        log_info(session_id, container_name, "Starting the master script", "RUNNING")
        
        # Clean output directory before starting
        for file in os.listdir(output_directory):
            if file.endswith('.csv'):
                file_path = os.path.join(output_directory, file)
                try:
                    os.remove(file_path)
                except Exception as e:
                    log_error(session_id, container_name, f"Failed to remove file {file}", str(e))
                    raise  # Re-raise to stop pipeline
        
        config = load_config()
        await run_endpoints(config, session_id)
    except Exception as e:
        error_occurred = True
        log_error(session_id, container_name, "Error in master script execution", traceback.format_exc())
    finally:
        # Clean output directory only if there was an error
        if error_occurred:
            for file in os.listdir(output_directory):
                if file.endswith('.csv'):
                    file_path = os.path.join(output_directory, file)
                    try:
                        os.remove(file_path)
                    except Exception as e:
                        log_error(session_id, container_name, f"Failed to remove file {file} during cleanup", str(e))

        # Stop the metrics collection
        metrics_task.cancel()
        try:
            metrics = await metrics_task
        except asyncio.CancelledError:
            metrics = await calculate_metrics_async()  # Get final metrics

        # Calculate total runtime
        total_runtime = calculate_duration(start_time)
        
        # Calculate total directory size
        total_size_mb = get_directory_size(output_directory)

        # Log final metrics
        log_metrics(
            session_id=session_id,
            container_name=container_name,
            endpoint=None,
            message="Performance metrics for entire run",
            total_time=total_runtime,
            total_items=None,
            total_pages=None,
            average_time_per_page=None,
            metrics=metrics,
            size_mb=total_size_mb
        )

        log_info(session_id, container_name, "Finished running all endpoints", 
                "SUCCESSFUL" if not error_occurred else "FAILED")

if __name__ == "__main__":
    asyncio.run(main())