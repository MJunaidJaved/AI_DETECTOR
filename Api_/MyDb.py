import psycopg2

def get_db():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="digitalaxis_db",
            user="admin",
            password="1234"
        )
        print("Connected Successfully")
        return conn

    except Exception as e:
        print("Connection Failed:", e)
        return None

get_db()
