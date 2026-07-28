import psycopg

DATABASE_URL = "postgresql://postgres:mayudiv@localhost:5432/langgraph_memory"

conn = psycopg.connect(DATABASE_URL)

print("Connected successfully!")