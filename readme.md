# Assignment 2: Hybrid Data System Analysis

## Preprocessing Step 0 - Environment Setup

Please follow the steps in the `venv-setup` folder to install necessary dependencies before running any code.

## Step 1 - Database Schema Setup

DDL SQL queries for creating tables can be found in the `DDL.sql` file.

## Step 2 - Database Operations

Run `main.py` to perform all necessary database operations and populate the system with test data.

## Step 3 - PostgreSQL Analysis Queries

SQL queries for analysis are located in the `analysis.sql` file. Corresponding query result screenshots are available in the `screenshots` folder.

## Step 5a - ETL Pipeline Execution

Run the `pipeline.py` file to execute the ETL pipeline operations. Screenshots of the pipeline results are located in the `screenshots` folder.

## Step 5b - MongoDB Query Execution

Run the `mongo-queries.py` file to execute MongoDB queries via Python. MongoDB Compass GUI query results are available in the `screenshots` folder.

## Part 8: MongoDB Pipeline Analysis

### Advantages

1. **Improved Read Performance**  
   MongoDB's denormalized document structure provides faster analytical queries compared to complex SQL joins in PostgreSQL. The complexity of writing the query is largely reduced.

2. **Enhanced Read Scalability**  
   MongoDB supports horizontal scaling across multiple servers, making it better suited for handling high volumes of read operations. In class we concluded that NoSQL databases are better for OLAP.

### Disadvantages

1. **Data Redundancy Issues**  
   Storing the same data in both systems creates storage inefficiency and potential data consistency problems. Especially considering the pipeline script only runs once and currently does not reflect a real system.

2. **Increased Development Complexity**  
   Maintaining two database systems, ETL pipelines, and ensuring data synchronization requires significant development effort. It was not fun writing so much code.

3. **Data Latency Concerns**  
   The manual ETL process introduces delays between PostgreSQL updates and MongoDB availability, potentially leading to stale analytical data.

## Part 9: Incremental Load Implementation

Locate the corresponding pipeline alteration code in the `bonus-pipeline.py` file.
Make note of the instructions in the bottom of the file for a scheduled version demo.

```python
    run_incremental_etl()

    # Or uncomment to run scheduled version
    # schedule_etl()
```

### How to Ignore Already Inserted Orders

- **Timestamp Tracking**: Store last successful ETL run timestamp in MongoDB metadata collection.
- **Filtered Extraction**: Only extract orders with `order_date > last_run_timestamp` from PostgreSQL.
- **Duplicate Prevention**: Create unique index on `order_id` in MongoDB to block duplicate inserts.

### Scheduling Method

- **Looping & Sleeping**: Use Python's `time.sleep()` in while loop for basic scheduling.

### Duplicate Insertion Impact

- **Integrity Loss**: Reporting data becomes unreliable and inconsistent, causing inaccuracy in analytical results.

### Tradeoffs: Incremental vs Full Load

**Advantage**

- Much faster execution time and lower resource consumption.

**Disadvantage**

- More complex implementation and debugging.
- Risk of data loss if timestamp tracking fails.
