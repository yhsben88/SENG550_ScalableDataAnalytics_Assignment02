# mongodb_queries.py
from pymongo import MongoClient

class MongoDBManager:
    def __init__(self, dbname='seng550-assignment2-db', collection='orders_summary', host='localhost', port=27017):
        self.client = MongoClient(host, port)
        self.db = self.client[dbname]
        self.collection = self.db[collection]
    
    def query_1_cities_per_customer(self):
        """1. Number of cities each customer has lived in"""
        pipeline = [
            {
                "$group": {
                    "_id": "$customer_id",
                    "customer_name": {"$first": "$customer_name"},
                    "cities_lived": {"$addToSet": "$customer_city"}
                }
            },
            {
                "$project": {
                    "customer_id": "$_id",
                    "customer_name": 1,
                    "number_of_cities": {"$size": "$cities_lived"},
                    "cities": "$cities_lived"
                }
            }
        ]
        
        results = list(self.collection.aggregate(pipeline))
        print("=== Query 1: Number of cities each customer has lived in ===")
        for result in results:
            print(f"Customer {result['customer_id']} ({result['customer_name']}): {result['number_of_cities']} cities - {result['cities']}")
        return results
    
    def query_2_total_amount_per_city(self):
        """2. Total amount sold per city"""
        pipeline = [
            {
                "$group": {
                    "_id": "$customer_city",
                    "total_amount": {"$sum": "$amount"}
                }
            },
            {
                "$sort": {"total_amount": -1}
            }
        ]
        
        results = list(self.collection.aggregate(pipeline))
        print("\n=== Query 2: Total amount sold per city ===")
        for result in results:
            print(f"City {result['_id']}: ${result['total_amount']:.2f}")
        return results
    
    def query_3_total_price_amount_difference(self):
        """3. Total difference between price and amount"""
        pipeline = [
            {
                "$group": {
                    "_id": None,
                    "total_difference": {
                        "$sum": {"$subtract": ["$product_price", "$amount"]}
                    },
                    "total_price": {"$sum": "$product_price"},
                    "total_amount": {"$sum": "$amount"}
                }
            }
        ]
        
        results = list(self.collection.aggregate(pipeline))
        print("\n=== Query 3: Total difference between price and amount ===")
        if results:
            result = results[0]
            print(f"Total Price: ${result['total_price']:.2f}")
            print(f"Total Amount: ${result['total_amount']:.2f}")
            print(f"Total Difference: ${result['total_difference']:.2f}")
        return results
    
    def query_4_orders_for_customer(self, customer_id="C1"):
        """4. Orders for a specific customer"""
        query = {"customer_id": customer_id}
        projection = {
            "_id": 0,
            "order_id": 1,
            "order_date": 1,
            "customer_city": 1,
            "product_name": 1,
            "product_price": 1,
            "amount": 1
        }
        
        results = list(self.collection.find(query, projection).sort("order_date", 1))
        print(f"\n=== Query 4: Orders for customer {customer_id} ===")
        for result in results:
            print(f"Order {result['order_id']}: {result['product_name']} - Price: ${result['product_price']:.2f}, Paid: ${result['amount']:.2f}, City: {result['customer_city']}, Date: {result['order_date']}")
        return results
    
    def close(self):
        self.client.close()

def run_mongodb_analysis():
    """Function to run all MongoDB analysis queries"""
    mongo = MongoDBManager()
    try:

        # Run all queries
        mongo.query_1_cities_per_customer()
        mongo.query_2_total_amount_per_city()
        mongo.query_3_total_price_amount_difference()
        mongo.query_4_orders_for_customer("C1")
        
        # You can also query for C2
        mongo.query_4_orders_for_customer("C2")
        
    except Exception as e:
        print(f"Error during MongoDB analysis: {e}")
    finally:
        mongo.close()

if __name__ == "__main__":
    run_mongodb_analysis()