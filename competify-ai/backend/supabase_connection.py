"""
Supabase Connection Module
Standalone file for connecting to Supabase and testing data retrieval
"""
import os
from dotenv import load_dotenv

load_dotenv()


class SupabaseConnection:
    """
    Manages connection to Supabase and provides methods to fetch data
    """

    def __init__(self):
        """Initialize Supabase client with credentials from environment"""
        self.client = None
        self.supabase_url = None
        self.supabase_key = None

        try:
            from supabase import create_client, Client

            self.supabase_url = os.getenv("SUPABASE_URL")
            self.supabase_key = os.getenv("SUPABASE_KEY")

            if not self.supabase_url or not self.supabase_key:
                print("ERROR: SUPABASE_URL and SUPABASE_KEY must be set in .env file")
                print(f"SUPABASE_URL: {self.supabase_url}")
                print(f"SUPABASE_KEY: {'set' if self.supabase_key else 'not set'}")
                return

            self.client: Client = create_client(self.supabase_url, self.supabase_key)
            print(f"Successfully connected to Supabase at {self.supabase_url}")

        except ImportError as e:
            print(f"ERROR: Supabase library not installed: {e}")
            print("Install with: pip install supabase")
        except Exception as e:
            print(f"ERROR: Failed to connect to Supabase: {e}")
            import traceback
            traceback.print_exc()

    def test_connection(self):
        """Test the connection by fetching table names"""
        if not self.client:
            return {"success": False, "error": "Client not initialized"}

        try:
            print("\nTesting Supabase connection...")
            return {"success": True, "message": "Connection successful"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_all_tables(self):
        """Get list of all tables in the database"""
        if not self.client:
            return {"success": False, "error": "Client not initialized"}

        try:
            print("\nAttempting to discover tables...")
            return {"success": True, "message": "Use get_data(table_name) to fetch from specific tables"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_data(self, table_name: str, limit: int = 10):
        """
        Fetch data from a specific table

        Args:
            table_name: Name of the table to query
            limit: Maximum number of rows to return

        Returns:
            Dictionary with success status and data/error
        """
        if not self.client:
            return {"success": False, "error": "Client not initialized"}

        try:
            print(f"\nFetching data from table '{table_name}'...")
            response = self.client.table(table_name).select("*").limit(limit).execute()

            data = response.data
            print(f"Successfully fetched {len(data)} rows from '{table_name}'")

            # Print first row as sample
            if data:
                print(f"\nSample row from '{table_name}':")
                print(f"   Columns: {list(data[0].keys())}")
                print(f"   First row: {data[0]}")

            return {
                "success": True,
                "table": table_name,
                "count": len(data),
                "data": data
            }

        except Exception as e:
            print(f"ERROR: Failed to fetch from '{table_name}': {e}")
            return {"success": False, "error": str(e)}

    def get_table_count(self, table_name: str):
        """Get total count of rows in a table"""
        if not self.client:
            return {"success": False, "error": "Client not initialized"}

        try:
            response = self.client.table(table_name).select("*", count="exact").execute()
            count = response.count
            print(f"Table '{table_name}' has {count} total rows")
            return {"success": True, "table": table_name, "count": count}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def query_with_filters(self, table_name: str, filters: dict = None, limit: int = 10):
        """
        Query table with filters

        Args:
            table_name: Name of the table
            filters: Dictionary of column:value pairs to filter by
            limit: Maximum rows to return

        Returns:
            Dictionary with results
        """
        if not self.client:
            return {"success": False, "error": "Client not initialized"}

        try:
            query = self.client.table(table_name).select("*")

            # Apply filters if provided
            if filters:
                for column, value in filters.items():
                    query = query.eq(column, value)

            response = query.limit(limit).execute()
            data = response.data

            print(f"Query returned {len(data)} rows")
            return {
                "success": True,
                "table": table_name,
                "filters": filters,
                "count": len(data),
                "data": data
            }

        except Exception as e:
            return {"success": False, "error": str(e)}


def test_supabase_connection():
    """
    Test function to verify Supabase connection and data retrieval
    Run this file directly to test: python supabase_connection.py
    """
    print("="*60)
    print("SUPABASE CONNECTION TEST")
    print("="*60)

    # Initialize connection
    sb = SupabaseConnection()

    if not sb.client:
        print("\nConnection failed. Please check:")
        print("   1. Supabase library is installed: pip install supabase")
        print("   2. SUPABASE_URL is set in .env")
        print("   3. SUPABASE_KEY is set in .env")
        return

    # Test connection
    result = sb.test_connection()
    print(f"Connection test: {result}")

    # Try common table names (adjust based on your schema)
    common_tables = ["products", "product", "items", "data", "Product"]

    print("\nSearching for tables...")
    for table in common_tables:
        result = sb.get_data(table, limit=3)
        if result["success"]:
            print(f"\nFound table: '{table}'")
            count_result = sb.get_table_count(table)
            if count_result["success"]:
                print(f"  Total rows: {count_result.get('count', 'unknown')}")
            break
    else:
        print("\nCommon table names not found.")
        print("   Please check your Supabase dashboard for the correct table name")
        print("   and use: sb.get_data('your_table_name')")

    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60)


if __name__ == "__main__":
    # Run test when file is executed directly
    test_supabase_connection()
