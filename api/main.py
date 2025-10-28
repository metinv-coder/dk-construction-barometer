# api/main.py
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles 
import psycopg2
import os
import json

app = FastAPI(title="DK Construction Barometer API")
app.mount("/web", StaticFiles(directory="web", html=True), name="web")

# Database connection details (match docker-compose)
DB_NAME = os.getenv("PGDATABASE", "barometer")
DB_USER = os.getenv("PGUSER", "postgres")
DB_PASS = os.getenv("PGPASSWORD", "postgres")
DB_HOST = os.getenv("PGHOST", "localhost")
DB_PORT = os.getenv("PGPORT", "5432")


def get_connection():
    return psycopg2.connect(
        host=DB_HOST, user=DB_USER, password=DB_PASS, dbname=DB_NAME, port=DB_PORT
    )


@app.get("/")
def root():
    """Simple welcome endpoint"""
    return {"message": "Welcome to DK Construction Barometer API"}


@app.get("/metrics")
def get_metrics(window: str = Query("90d"), level: str = Query("kommune")):
    """Return tender counts and values per kommune for the given window."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT ref_name AS kommune, tender_count, total_value_dkk
        FROM v_metrics_latest_kommune
        WHERE window_label = %s
        ORDER BY total_value_dkk DESC;
        """,
        (window,),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    data = [
        {"kommune": r[0], "tender_count": r[1], "total_value_dkk": float(r[2])}
        for r in rows
    ]
    return data
