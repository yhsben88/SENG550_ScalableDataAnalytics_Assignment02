# incremental_pipeline.py
import pymongo
from pymongo import MongoClient
import psycopg2
from datetime import datetime, timedelta
import time

class IncrementalETLPipeline:
    def __init__(self, pg_config, mongo_config):
        self.pg_conn = psycopg2.connect(**pg_config)
        self.pg_cursor = self.pg_conn.cursor()
        
        self.mongo_client = MongoClient(mongo_config['uri'])
        self.mongo_db = self.mongo_client[mongo_config['dbname']]
        self.mongo_collection = self.mongo_db[mongo_config['collection']]
        
        # Create index for order_id to prevent duplicates
        self.mongo_collection.create_index("order_id", unique=True)
    
    def get_last_run_timestamp(self):
        """Get the timestamp of the last successful ETL run"""
        # Store last run timestamp in a metadata collection
        metadata_collection = self.mongo_db['etl_metadata']
        last_run = metadata_collection.find_one({"type": "last_run"})
        return last_run['timestamp'] if last_run else datetime.min
    
    def update_last_run_timestamp(self):
        """Update the last run timestamp to current time"""
        metadata_collection = self.mongo_db['etl_metadata']
        metadata_collection.update_one(
            {"type": "last_run"},
            {"$set": {"timestamp": datetime.now()}},
            upsert=True
        )
    
    def incremental_etl(self):
        """Incremental ETL loading only new orders since last run"""
        last_run = self.get_last_run_timestamp()
        print(f"Last ETL run: {last_run}")
        
        query = """
        SELECT 
            fo.order_id,
            fo.order_date,
            fo.customer_id,
            dc.name as customer_name,
            dc.city as customer_city,
            fo.product_id,
            dp.name as product_name,
            dp.price as product_price,
            fo.amount
        FROM fact_orders fo
        JOIN dim_customers dc ON fo.customer_id = dc.customer_id 
            AND fo.order_date >= dc.start_date 
            AND fo.order_date < dc.end_date
        JOIN dim_products dp ON fo.product_id = dp.product_id 
            AND fo.order_date >= dp.start_date 
            AND fo.order_date < dp.end_date
        WHERE fo.order_date > %s
        """
        
        self.pg_cursor.execute(query, (last_run,))
        results = self.pg_cursor.fetchall()
        
        documents = []
        for row in results:
            doc = {
                'order_id': row[0],
                'order_date': row[1],
                'customer_id': row[2],
                'customer_name': row[3],
                'customer_city': row[4],
                'product_id': row[5],
                'product_name': row[6],
                'product_price': float(row[7]),
                'amount': float(row[8])
            }
            documents.append(doc)
        
        if documents:
            try:
                # Using ordered=False to continue inserting even if duplicates occur
                self.mongo_collection.insert_many(documents, ordered=False)
                print(f"Incrementally inserted {len(documents)} new documents into MongoDB")
            except pymongo.errors.BulkWriteError as e:
                print(f"Some duplicates skipped: {len(e.details['writeErrors'])} errors")
        
        # Update the last run timestamp
        self.update_last_run_timestamp()
        return len(documents)
    
    def close(self):
        self.pg_cursor.close()
        self.pg_conn.close()
        self.mongo_client.close()

# Configuration
pg_config = {
    'dbname': 'assignment2_storedb',
    'host': 'localhost',
    'port': '5432'
}

mongo_config = {
    'uri': 'mongodb://localhost:27017/',
    'dbname': 'seng550-assignment2-db',
    'collection': 'orders_summary'
}

def run_incremental_etl():
    """Run incremental ETL once"""
    etl = IncrementalETLPipeline(pg_config, mongo_config)
    try:
        count = etl.incremental_etl()
        print(f"Incremental ETL completed! Processed {count} new records.")
    except Exception as e:
        print(f"Error during incremental ETL: {e}")
    finally:
        etl.close()

def schedule_etl():
    """Schedule ETL to run every 5 minutes (basic implementation)"""
    print("Starting scheduled ETL (every 5 minutes)...")
    while True:
        try:
            run_incremental_etl()
            print("Waiting 5 minutes until next run...")
            time.sleep(300)  # 5 minutes = 300 seconds
        except KeyboardInterrupt:
            print("ETL scheduling stopped by user")
            break
        except Exception as e:
            print(f"Scheduled ETL error: {e}")
            time.sleep(300)  # Wait 5 minutes before retry

if __name__ == "__main__":
    # Run once
    run_incremental_etl()
    
    # Or uncomment to run scheduled version
    # schedule_etl()