# Example Data Pipeline Template

A containerized Python application template designed for building scalable data pipelines. This template provides a foundation for creating data processing applications that can retrieve and process data from various sources. The application is modular and easily extendable, allowing you to add new endpoints and processing scripts as needed.

## Project Structure
```
/project
├── Containerfile # Container definition
├── requirements.txt # Python dependencies
├── src/
│   ├── app/
│   │   ├── master.py # Main orchestrator script
│   │   ├── endpoints/ # Directory for endpoint scripts
│   │   │   ├── example_endpoint.py
│   │   ├── config/ # Configuration files
│   │   │   └── config.json
│   │   └── utils.py # Utility functions
 ```

## Setup

1. **Environment Variables**

   Create a `.env` file in the root directory of your project based on the `.env.example` file. Ensure all necessary environment variables are set, such as:

   - `CONTAINER_NAME`: Replace with your desired container name for logging purposes.
   - `OUTPUT_DIRECTORY`: Replace with the directory where output data will be written.

## Configuration

- **Endpoints**: Define the endpoints to run in `src/app/config/config.json`. Each endpoint should have a corresponding script in the `src/app/endpoints/` directory.

  ```json
  {
      "endpoints": [
          "example"
      ]
  }
  ```

## Logging

- The application uses a structured logging approach, outputting logs in JSON format for easy parsing and analysis. Logs include various levels such as INFO, ERROR, and METRIC, and are tagged with the container name for easy identification.

### Example Log Output

1. **Starting the Script**: When the script starts, it logs an informational message indicating the start of the master script.

   ```json
   {
       "session_id": "unique-session-id",
       "timestamp": "2023-10-12T10:00:00Z",
       "level": "INFO",
       "container_name": "example_data_pipeline",
       "message": "Starting the master script",
       "status": "RUNNING"
   }
   ```

2. **Running an Endpoint**: For each endpoint specified in the configuration, an informational log is generated.

   ```json
   {
       "session_id": "unique-session-id",
       "timestamp": "2023-10-12T10:00:01Z",
       "level": "INFO",
       "container_name": "example_data_pipeline",
       "endpoint": "example_endpoint",
       "message": "Running endpoint",
       "status": "RUNNING"
   }
   ```

3. **Error During Endpoint Execution**: If an error occurs while running an endpoint, an error log is generated, followed by details of the error.

   ```json
   {
       "session_id": "unique-session-id",
       "timestamp": "2023-10-12T10:00:02Z",
       "level": "ERROR",
       "container_name": "example_data_pipeline",
       "endpoint": "example_endpoint",
       "message": "Error running endpoint",
       "status": "FAILED",
       "error_details": "Traceback (most recent call last): ..."
   }
   ```

4. **Finished Running All Endpoints**: Once all endpoints have been processed, a final informational log is generated.

   ```json
   {
       "session_id": "unique-session-id",
       "timestamp": "2023-10-12T10:00:03Z",
       "level": "INFO",
       "container_name": "example_data_pipeline",
       "message": "Finished running all endpoints",
       "status": "SUCCESSFUL"
   }
   ```

5. **Performance Metrics**: After execution, performance metrics are logged, including total runtime, resource usage, and file sizes.

   ```json
   {
       "session_id": "unique-session-id",
       "timestamp": "2023-10-12T10:00:04Z",
       "level": "METRIC",
       "container_name": "example_data_pipeline",
       "message": "Performance metrics",
       "total_time": 120,
       "total_items": 1000,
       "total_pages": 10,
       "average_time_per_page": 12,
       "top_ram_usage_mb": 150,
       "average_ram_usage_mb": 100,
       "top_cpu_usage": 80,
       "average_cpu_usage": 50,
       "file_size_mb": 5
   }
   ```

## Extending the Template

- **Add New Endpoints**: Create a new Python script in the `src/app/endpoints/` directory. Ensure it defines a `run()` function.
- **Update Configuration**: Add the new endpoint to the `endpoints` list in `config.json`.

## Example Endpoint

- `example_endpoint.py` is a template for creating new endpoint scripts. It includes a `run()` function where you can implement your data processing logic.

## Notes

- This template is designed to be flexible and scalable, making it suitable for a variety of data processing tasks.
- Ensure that your environment is set up to handle the necessary permissions and security contexts.

## Cursor Prompt Template

When starting a new data pipeline project using this template, provide the following prompt to Cursor:

```
I want to build a new data pipeline using the template-source-system/pipeline template. Here are the details:

1. Project Details:
- Project Name: [Your project name]
- Container Name: [Your container name]
- Output Directory: [Your output directory path]

2. Endpoint Information:
For each endpoint, provide:
- Endpoint Name: [Name]
- Source Type: [API/Database/File]
- Documentation Link: [URL to API docs/schema]
- Authentication: [Auth method and details]
- Data Format: [JSON/CSV/XML/etc.]
- Required Fields: [List of fields to extract]
- Transformation Rules: [Any data transformations needed]
- Rate Limits: [Requests per minute/second/hour]

3. Processing Requirements:
- Expected Volume: [Records per run]
- Processing Frequency: [How often to run]
- Time Constraints: [Max runtime]
- Resource Limits: [CPU/Memory requirements]

4. Output Requirements:
- Output Format: [Desired output format]
- File Naming: [Naming convention]
- Data Organization: [How to organize output]
- Retention: [How long to keep data]

5. Additional Requirements:
- Custom Error Handling: [Any specific error handling needs]
- Monitoring Needs: [Additional metrics to track]
- Security Requirements: [Any specific security needs]
- Integration Points: [Where data will be consumed]

Please use this information to:
1. Configure the pipeline
2. Create necessary endpoint scripts
3. Set up appropriate error handling
4. Implement required transformations
5. Configure monitoring and logging
```

This prompt will help Cursor understand your requirements and build a customized pipeline based on this template.
