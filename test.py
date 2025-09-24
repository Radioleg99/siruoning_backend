import psycopg2

try:
    conn = psycopg2.connect(
        dbname="postgres",
        user="postgres",
        password="@derzauberberg125",  # 用原始密码，不要写成 %40
        host="aws-1-eu-north-1.pooler.supabase.com",
        port="6543"
    )
    print("✅ Connected to Supabase!")
    conn.close()
except Exception as e:
    print("❌ Connection failed:", e)

