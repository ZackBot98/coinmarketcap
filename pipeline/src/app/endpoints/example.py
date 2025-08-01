import os
import json
import aiohttp
import asyncio
import csv
from dotenv import load_dotenv
import traceback
import re
from utils import (
    configure_logging,
    calculate_metrics_async,
    log_info,
    log_error,
    log_metrics,
    get_current_time,
    calculate_duration,
    log_file_size
)

# Load environment variables from .env file
load_dotenv()

# Configure logging
container_name = os.getenv('CONTAINER_NAME', 'unknown_container')
configure_logging(container_name)

# Define the fields we want to extract
FIELDS = [
    'id',
    'name',
    'description',
    'url',
    'site_id',
    'type_id',
    'owner_id',
    'az_vendor_id',
    'meta',
    'created',
    'updated',
    'slug_id',
    'enable_hidden'
]

async def fetch_data(session, url, headers, retries=5):
    for attempt in range(retries):
        try:
            async with session.get(url, headers=headers) as response:
                response.raise_for_status()
                return await response.json()
        except aiohttp.ClientResponseError as e:
            if 500 <= e.status < 600 and attempt < retries - 1:
                wait_time = 5 * (2 ** attempt)
                await asyncio.sleep(wait_time)
            else:
                raise
        except Exception as e:
            raise
    return None

async def main(output_directory, session_id):
    endpoint_name = os.path.splitext(os.path.basename(__file__))[0]
    start_time = get_current_time()
    all_items_count = 0
    
    try:
        # Start collecting metrics asynchronously
        metrics_task = asyncio.create_task(calculate_metrics_async())
        
        # Get auth token
        client_id = os.getenv('LIBGUIDES_CLIENT_ID')
        client_secret = os.getenv('LIBGUIDES_CLIENT_SECRET')
        
        if not client_id or not client_secret:
            raise ValueError("LibGuides API credentials not found in environment variables")
            
        # Get OAuth token
        async with aiohttp.ClientSession() as session:
            token_response = await session.post(
                'https://lgapi-us.libapps.com/1.2/oauth/token',
                data={
                    'grant_type': 'client_credentials',
                    'client_id': client_id,
                    'client_secret': client_secret
                }
            )
            token_data = await token_response.json()
            auth_token = token_data['access_token']
            
            # Setup for API call
            url = 'https://lgapi-us.libapps.com/1.2/assets'
            headers = {
                'Authorization': f'Bearer {auth_token}',
                'Content-Type': 'application/json'
            }
            
            # Make the request
            data = await fetch_data(session, url, headers)
            
            # Get items from response
            if isinstance(data, list):
                items = data
            else:
                items = data.get('data', [])
            
            all_items_count = len(items)
            
            # Write to CSV file
            os.makedirs(output_directory, exist_ok=True)
            filename = "assets.csv"
            filepath = os.path.join(output_directory, filename)
            
            # Filter items to only include defined fields
            filtered_items = []
            for item in items:
                filtered_item = {}
                for field in FIELDS:
                    value = item.get(field)
                    filtered_item[field] = str(value) if value is not None else ''
                filtered_items.append(filtered_item)
            
            # Create CSV file with single 'data' column
            with open(filepath, 'w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['data'])  # Write header
                for item in filtered_items:
                    writer.writerow([json.dumps(item)])  # Write each item as a JSON string
            
    except Exception as e:
        log_error(session_id, container_name, "Error during execution", traceback.format_exc(), endpoint_name)
        raise  # Re-raise the exception so master.py knows there was an error
    finally:
        # Stop the metrics collection
        metrics_task.cancel()
        try:
            metrics = await metrics_task
        except asyncio.CancelledError:
            metrics = await calculate_metrics_async()

        # Calculate total runtime
        total_runtime = calculate_duration(start_time)
        size_mb = log_file_size(filepath)

        # Log final metrics
        log_metrics(
            session_id=session_id,
            container_name=container_name,
            endpoint=endpoint_name,
            message="Performance metrics for endpoint",
            total_time=total_runtime,
            total_items=all_items_count,
            total_pages=1,  # Single page for this endpoint
            average_time_per_page=total_runtime,
            metrics=metrics,
            size_mb=size_mb
        ) 