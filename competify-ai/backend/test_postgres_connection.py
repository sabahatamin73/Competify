# """
# Test PostgreSQL Connection to Supabase
# Run this script to verify your SUPABASE_DATABASE_URL is correct
# """
# import os
# import psycopg2
# from psycopg2.extras import RealDictCursor
# from dotenv import load_dotenv

# load_dotenv()


# def test_connection():
#     print("=" * 70)
#     print("SUPABASE POSTGRESQL CONNECTION TEST")
#     print("=" * 70)

#     # Check for connection string
#     connection_string = os.getenv("SUPABASE_DATABASE_URL")

#     if not connection_string:
#         print("\n❌ SUPABASE_DATABASE_URL not found in .env file")
#         print("\nTo fix this:")
#         print("1. Go to: https://supabase.com/dashboard/project/ingjqfjzbdnpmbnyflqs/settings/database")
#         print("2. Find 'Connection string' section")
#         print("3. Click 'URI' tab")
#         print("4. Copy the full connection string")
#         print("5. Add to .env file as:")
#         print("\n   SUPABASE_DATABASE_URL=postgresql://postgres.[PROJECT]:[PASSWORD]@[HOST]:[PORT]/postgres")
#         print("\nExample:")
#         print("   SUPABASE_DATABASE_URL=postgresql://postgres.xyz:pass123@aws-0-us-east-1.pooler.supabase.com:6543/postgres")
#         return

#     # Mask password in output
#     masked_string = connection_string
#     if ":" in connection_string and "@" in connection_string:
#         parts = connection_string.split(":")
#         if len(parts) >= 3:
#             password_part = parts[2].split("@")[0]
#             masked_string = connection_string.replace(password_part, "***PASSWORD***")

#     print(f"\n✓ Found SUPABASE_DATABASE_URL in .env")
#     print(f"  Connection string: {masked_string}")

#     # Try to connect
#     print("\nAttempting to connect to PostgreSQL...")
#     try:
#         conn = psycopg2.connect(connection_string)
#         cursor = conn.cursor(cursor_factory=RealDictCursor)

#         print("✓ Successfully connected to PostgreSQL!")

#         # Test a simple query
#         print("\nTesting query: SELECT COUNT(*) FROM products")
#         cursor.execute("SELECT COUNT(*) as count FROM products")
#         result = cursor.fetchone()

#         if result:
#             print(f"✓ Query successful! Found {result['count']} products in database")

#         # Get table info
#         cursor.execute("""
#             SELECT column_name, data_type
#             FROM information_schema.columns
#             WHERE table_name = 'products'
#             LIMIT 10
#         """)
#         columns = cursor.fetchall()

#         if columns:
#             print("\n✓ Products table columns:")
#             for col in columns:
#                 print(f"   - {col['column_name']} ({col['data_type']})")

#         cursor.close()
#         conn.close()

#         print("\n" + "=" * 70)
#         print("✅ CONNECTION TEST PASSED - Your pipeline should work now!")
#         print("=" * 70)

#     except psycopg2.OperationalError as e:
#         error_msg = str(e)
#         print(f"\n❌ Connection failed: {error_msg}")

#         if "could not translate host name" in error_msg:
#             print("\n🔧 ISSUE: Invalid hostname in connection string")
#             print("\nThe hostname format is wrong. Make sure you copied the FULL connection string from Supabase dashboard.")
#             print("It should look like:")
#             print("   postgresql://postgres.[PROJECT]:[PASSWORD]@aws-0-us-east-1.pooler.supabase.com:6543/postgres")
#             print("\nNOT like:")
#             print("   postgresql://postgres:[PASSWORD]@db.[PROJECT].supabase.co:5432/postgres")

#         elif "password authentication failed" in error_msg:
#             print("\n🔧 ISSUE: Wrong password")
#             print("\nThe password in your connection string is incorrect.")
#             print("Get the correct password from Supabase dashboard or reset it.")

#         elif "timeout" in error_msg.lower():
#             print("\n🔧 ISSUE: Connection timeout")
#             print("\nCheck your internet connection and firewall settings.")

#         else:
#             print("\n🔧 ISSUE: Unknown connection error")
#             print("Check the connection string format and credentials.")

#     except Exception as e:
#         print(f"\n❌ Unexpected error: {e}")


# if __name__ == "__main__":
#     test_connection()


"""
Test Supabase Connection using Python client
Run this script to verify your SUPABASE_URL and SUPABASE_ANON_KEY are correct
"""
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

def test_supabase_connection():
    print("=" * 70)
    print("SUPABASE CONNECTION TEST")
    print("=" * 70)

    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_ANON_KEY")

    if not url or not key:
        print("\n❌ SUPABASE_URL or SUPABASE_ANON_KEY not found in .env file")
        print("Add them like this:")
        print("SUPABASE_URL=https://xxcewnergjdqrvihxaai.supabase.co")
        print("SUPABASE_ANON_KEY=<your_anon_key_here>")
        return

    print(f"\n✓ Found SUPABASE_URL and ANON_KEY in .env")

    # Create client
    supabase = create_client(url, key)

    try:
        # Test: fetch some products
        response = supabase.table("products").select("*").limit(5).execute()

        if response.data is not None:
            print(f"\n✓ Successfully fetched {len(response.data)} products")
            for product in response.data:
                print(f" - {product.get('name')} | Price: {product.get('price')}")
        else:
            print("\n⚠️ No data returned. Check your table and permissions.")

        print("\n" + "=" * 70)
        print("✅ SUPABASE CLIENT CONNECTION TEST PASSED!")
        print("=" * 70)

    except Exception as e:
        print(f"\n❌ Connection or query failed: {e}")


if __name__ == "__main__":
    test_supabase_connection()
