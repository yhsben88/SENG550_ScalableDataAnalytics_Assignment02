import psycopg2
from datetime import datetime

class PostgreSQLManager:
    def __init__(self, dbname, host='localhost', port='5432'):
        self.conn = psycopg2.connect(
            dbname=dbname,
            host=host,
            port=port
        )
        self.cursor = self.conn.cursor()
    
    def add_product(self, product_id, name, category, price):
        """Add a new product - always creates first version"""
        self.cursor.execute("""
            INSERT INTO dim_products (product_id, name, category, price)
            VALUES (%s, %s, %s, %s)
        """, (product_id, name, category, price))
        self.conn.commit()
    
    def add_customer(self, customer_id, name, email, city):
        """Add a new customer - always creates first version"""
        self.cursor.execute("""
            INSERT INTO dim_customers (customer_id, name, email, city)
            VALUES (%s, %s, %s, %s)
        """, (customer_id, name, email, city))
        self.conn.commit()
    
    def update_customer_city(self, customer_id, new_city):
        """Update customer city using Type 2 SCD without is_current flag"""
        # Close current active version by setting end_date to current timestamp
        self.cursor.execute("""
            UPDATE dim_customers 
            SET end_date = CURRENT_TIMESTAMP
            WHERE customer_id = %s AND end_date = '9999-12-31 23:59:59'
        """, (customer_id,))
        
        # Get the most recent customer details to carry forward unchanged attributes
        self.cursor.execute("""
            SELECT name, email FROM dim_customers 
            WHERE customer_id = %s ORDER BY start_date DESC LIMIT 1
        """, (customer_id,))
        result = self.cursor.fetchone()
        
        if result:
            name, email = result
            # Insert new version with updated city and future end_date
            self.cursor.execute("""
                INSERT INTO dim_customers (customer_id, name, email, city, start_date, end_date)
                VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP, '9999-12-31 23:59:59')
            """, (customer_id, name, email, new_city))
            self.conn.commit()
    
    def update_product_price(self, product_id, new_price):
        """Update product price using Type 2 SCD without is_current flag"""
        # Close current active version
        self.cursor.execute("""
            UPDATE dim_products 
            SET end_date = CURRENT_TIMESTAMP
            WHERE product_id = %s AND end_date = '9999-12-31 23:59:59'
        """, (product_id,))
        
        # Get the most recent product details
        self.cursor.execute("""
            SELECT name, category FROM dim_products 
            WHERE product_id = %s ORDER BY start_date DESC LIMIT 1
        """, (product_id,))
        result = self.cursor.fetchone()
        
        if result:
            name, category = result
            # Insert new version with updated price
            self.cursor.execute("""
                INSERT INTO dim_products (product_id, name, category, price, start_date, end_date)
                VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP, '9999-12-31 23:59:59')
            """, (product_id, name, category, new_price))
            self.conn.commit()
    
    def add_order(self, order_id, product_id, customer_id, amount):
        """Add a new order"""
        self.cursor.execute("""
            INSERT INTO fact_orders (order_id, product_id, customer_id, amount)
            VALUES (%s, %s, %s, %s)
        """, (order_id, product_id, customer_id, amount))
        self.conn.commit()
    
    def get_current_customer_version(self, customer_id):
        """Helper method to get current customer version"""
        self.cursor.execute("""
            SELECT * FROM dim_customers 
            WHERE customer_id = %s AND end_date = '9999-12-31 23:59:59'
        """, (customer_id,))
        return self.cursor.fetchone()
    
    def get_current_product_version(self, product_id):
        """Helper method to get current product version"""
        self.cursor.execute("""
            SELECT * FROM dim_products 
            WHERE product_id = %s AND end_date = '9999-12-31 23:59:59'
        """, (product_id,))
        return self.cursor.fetchone()
    
    def close(self):
        self.cursor.close()
        self.conn.close()

# Execute the sequence of operations
def execute_operations():
    db = PostgreSQLManager("assignment2_storedb")
    
    try:
        # Clear existing data (for testing)
        db.cursor.execute("DELETE FROM fact_orders")
        db.cursor.execute("DELETE FROM dim_customers")
        db.cursor.execute("DELETE FROM dim_products")
        db.conn.commit()
        
        operations = [
            ("add_product", "P1", "Laptop", "Electronics", 1000),
            ("add_product", "P2", "Phone", "Electronics", 500),
            ("add_customer", "C1", "Alice", "alice@email.com", "New York"),
            ("add_customer", "C2", "Bob", "bob@email.com", "Boston"),
            ("add_order", "O1", "P1", "C1", 1000),
            ("update_customer_city", "C1", "Chicago"),
            ("update_product_price", "P1", 900),
            ("add_order", "O2", "P1", "C1", 850),
            ("update_customer_city", "C2", "Calgary"),
            ("add_order", "O3", "P2", "C2", 500),
            ("add_order", "O4", "P1", "C1", 900),
            ("update_customer_city", "C1", "San Francisco"),
            ("add_order", "O5", "P2", "C1", 450),
            ("add_order", "O6", "P1", "C2", 900)
        ]
        
        for op in operations:
            func_name = op[0]
            args = op[1:]
            
            if func_name == "add_product":
                db.add_product(*args)
            elif func_name == "add_customer":
                db.add_customer(*args)
            elif func_name == "update_customer_city":
                db.update_customer_city(*args)
            elif func_name == "update_product_price":
                db.update_product_price(*args)
            elif func_name == "add_order":
                db.add_order(*args)
            
            print(f"✅ Executed: {func_name} {args}")
            
        # Verify the final state
        print("\n=== Final State Verification ===")
        print("Current customer versions:")
        for customer_id in ['C1', 'C2']:
            current = db.get_current_customer_version(customer_id)
            if current:
                print(f"Customer {customer_id}: {current}")
        
        print("\nCurrent product versions:")
        for product_id in ['P1', 'P2']:
            current = db.get_current_product_version(product_id)
            if current:
                print(f"Product {product_id}: {current}")
                
    except Exception as e:
        print(f"Error: {e}")
        db.conn.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    execute_operations()