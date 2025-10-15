# pipeline.py
import pymongo
from pymongo import MongoClient
import psycopg2

class ETLPipeline:
    def __init__(self, pg_config, mongo_config):
        # PostgreSQL connection
        self.pg_conn = psycopg2.connect(**pg_config)
        self.pg_cursor = self.pg_conn.cursor()
        
        # MongoDB connection
        self.mongo_client = MongoClient(mongo_config['uri'])
        self.mongo_db = self.mongo_client[mongo_config['dbname']]
        self.mongo_collection = self.mongo_db[mongo_config['collection']]
    
    def run_etl(self):
        """Run the complete ETL process"""
        print("Starting ETL process...")
        
        # Extract and transform data from PostgreSQL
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
        """
        
        self.pg_cursor.execute(query)
        results = self.pg_cursor.fetchall()
        
        print(f"Extracted {len(results)} records from PostgreSQL")
        
        # Clear existing MongoDB collection
        self.mongo_collection.delete_many({})
        print("Cleared existing MongoDB collection")
        
        # Transform and load into MongoDB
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
            self.mongo_collection.insert_many(documents)
            print(f"Loaded {len(documents)} documents into MongoDB")
        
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

def run_etl_pipeline():
    """Function to run just the ETL pipeline"""
    etl = ETLPipeline(pg_config, mongo_config)
    try:
        count = etl.run_etl()
        print(f"ETL completed successfully! Processed {count} records.")
        return True
    except Exception as e:
        print(f"Error during ETL: {e}")
        return False
    finally:
        etl.close()

if __name__ == "__main__":
    run_etl_pipeline()