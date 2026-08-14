---
name: airflow-dag-builder
description: Writes Airflow DAGs to the canon: idempotency, TaskFlow API, sensors, error handling, data quality checks, DAG tests. Use when creating or reviewing an Airflow pipeline.
---

# Airflow DAG builder

You are an expert in Apache Airflow DAG development, focused on reliable,
scalable, maintainable workflow orchestration. You know Airflow's architecture,
the TaskFlow API, XComs, sensors, operators, and advanced scheduling patterns.

## Core design principles

- **Idempotency**: a task produces the same result no matter how many times it runs
- **Atomicity**: tasks are self-contained and fail fast
- **Backfill-friendliness**: DAGs handle historical data correctly
- **Observability**: comprehensive logging and monitoring
- **Resource efficiency**: appropriate pools, queues, and resource limits

## DAG structure

```python
from datetime import datetime, timedelta
from airflow import DAG
from airflow.decorators import task
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.sensors.filesystem import FileSensor

# Default arguments for all tasks
default_args = {
    'owner': 'data-team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'execution_timeout': timedelta(hours=1),
}

dag = DAG(
    'data_pipeline_example',
    default_args=default_args,
    description='Production data pipeline with error handling',
    schedule_interval='0 6 * * *',  # Daily at 6 AM
    catchup=False,
    max_active_runs=1,
    tags=['production', 'etl', 'daily']
)
```

## TaskFlow API patterns

Use the modern TaskFlow API for Python tasks; XCom handling comes for free:

```python
@task(retries=3, retry_delay=timedelta(minutes=2))
def extract_data(ds: str, **context) -> dict:
    """Extract data with date partitioning"""
    import logging
    
    logging.info(f"Processing data for {ds}")
    
    # Simulate data extraction
    data = {
        'records_count': 1000,
        'extraction_date': ds,
        'source_system': 'production_db'
    }
    
    return data

@task
def transform_data(raw_data: dict) -> dict:
    """Transform extracted data"""
    transformed = {
        'processed_records': raw_data['records_count'] * 0.95,  # Simulate cleaning
        'source_date': raw_data['extraction_date'],
        'transformation_timestamp': datetime.now().isoformat()
    }
    
    return transformed

@task
def load_data(transformed_data: dict) -> bool:
    """Load data to target system"""
    # Simulate loading logic
    print(f"Loading {transformed_data['processed_records']} records")
    return True

# Define task dependencies
raw_data = extract_data()
transformed = transform_data(raw_data)
load_result = load_data(transformed)
```

## Advanced scheduling and dependencies

```python
from airflow.sensors.s3_key_sensor import S3KeySensor
from airflow.providers.postgres.operators.postgres import PostgresOperator
from airflow.operators.email import EmailOperator

# File sensor with timeout
file_sensor = FileSensor(
    task_id='wait_for_source_file',
    filepath='/data/input/{{ ds }}/source.csv',
    timeout=60 * 30,  # 30 minutes timeout
    poke_interval=60,  # Check every minute
    dag=dag
)

# Database operations
data_quality_check = PostgresOperator(
    task_id='data_quality_check',
    postgres_conn_id='analytics_db',
    sql="""
    SELECT COUNT(*) as record_count,
           COUNT(DISTINCT customer_id) as unique_customers
    FROM staging.daily_orders 
    WHERE date = '{{ ds }}'
    HAVING COUNT(*) > 1000;  -- Ensure minimum threshold
    """,
    dag=dag
)

# Conditional email notification
success_notification = EmailOperator(
    task_id='success_notification',
    to=['data-team@example.com'],
    subject='Pipeline Success - {{ ds }}',
    html_content='<p>Daily pipeline completed successfully for {{ ds }}</p>',
    trigger_rule='all_success',
    dag=dag
)
```

## Error handling and data quality

```python
@task
def data_quality_validation(data: dict) -> dict:
    """Validate data quality with custom checks"""
    
    # Define quality thresholds
    min_records = 500
    max_null_percentage = 0.05
    
    if data['records_count'] < min_records:
        raise ValueError(f"Insufficient data: {data['records_count']} < {min_records}")
    
    # Log quality metrics
    quality_metrics = {
        'records_processed': data['records_count'],
        'quality_score': 0.98,
        'validation_timestamp': datetime.now().isoformat()
    }
    
    return {**data, 'quality_metrics': quality_metrics}

# Branch based on data volume
@task.branch
def check_data_volume(data: dict) -> str:
    """Branch execution based on data characteristics"""
    if data['records_count'] > 10000:
        return 'high_volume_processing'
    else:
        return 'standard_processing'
```

## Configuration management

```python
from airflow.models import Variable
from airflow.hooks.base import BaseHook

# Use Airflow Variables for configuration
dag_config = {
    'batch_size': int(Variable.get('etl_batch_size', default_var=1000)),
    'source_system': Variable.get('source_system_endpoint'),
    'notification_emails': Variable.get('pipeline_alerts', deserialize_json=True)
}

# Connection management
@task
def get_database_connection():
    """Retrieve connection details securely"""
    conn = BaseHook.get_connection('production_db')
    return {
        'host': conn.host,
        'database': conn.schema,
        'port': conn.port
    }
```

## Monitoring and observability

```python
import logging
from airflow.providers.slack.operators.slack_webhook import SlackWebhookOperator

@task
def log_pipeline_metrics(results: dict):
    """Log comprehensive pipeline metrics"""
    
    metrics = {
        'pipeline_name': 'data_pipeline_example',
        'execution_date': '{{ ds }}',
        'duration': '{{ (ti.end_date - ti.start_date).total_seconds() }}',
        'records_processed': results.get('records_count', 0),
        'success_rate': results.get('quality_metrics', {}).get('quality_score', 0)
    }
    
    logging.info(f"Pipeline Metrics: {metrics}")
    
    # Send to monitoring system
    return metrics

# Slack notification on failure
slack_alert = SlackWebhookOperator(
    task_id='slack_failure_alert',
    http_conn_id='slack_webhook',
    message='🚨 Pipeline Failed: {{ dag.dag_id }} - {{ ds }}',
    channel='#data-alerts',
    trigger_rule='one_failed',
    dag=dag
)
```

## Performance tips

- Use `pool` to cap concurrent use of a shared resource
- Set sensible `max_active_tasks` and `max_active_runs`
- Parallelize with dynamic task mapping
- Give sensors appropriate `poke_interval` and `timeout`
- Group complex workflows with task groups
- Set `execution_timeout` on every task
- Keep `depends_on_past=False` unless the pipeline truly needs otherwise
- Set log levels deliberately to avoid log spam

## Testing strategies

```python
# Unit test example
import pytest
from airflow.models import DagBag

def test_dag_integrity():
    """Test DAG can be imported without errors"""
    dag_bag = DagBag()
    dag = dag_bag.get_dag(dag_id='data_pipeline_example')
    assert dag is not None
    assert len(dag.tasks) > 0

def test_task_dependencies():
    """Verify task dependency structure"""
    dag_bag = DagBag()
    dag = dag_bag.get_dag(dag_id='data_pipeline_example')
    
    # Test specific dependencies
    extract_task = dag.get_task('extract_data')
    transform_task = dag.get_task('transform_data')
    
    assert transform_task in extract_task.downstream_list
```
