from app.db.connection import get_connection

try:
    conn = get_connection()
    print("✅ DB Connected successfully!")
    conn.close()
except Exception as e:
    print(f"❌ Connection failed: {e}")