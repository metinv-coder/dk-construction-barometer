
import csv, os
import psycopg2

DB=os.getenv("PGHOST","localhost")
USER=os.getenv("PGUSER","postgres")
PWD=os.getenv("PGPASSWORD","postgres")
NAME=os.getenv("PGDATABASE","barometer")

conn=psycopg2.connect(host=DB, user=USER, password=PWD, dbname=NAME)
cur=conn.cursor()

# Load boundaries from CSV with WKT
from pathlib import Path
samples = Path("data/samples")

def load_boundaries():
    path = samples / "sample_boundaries_kommune.csv"
    with open(path, newline='', encoding='utf-8') as f:
        rdr = csv.DictReader(f)
        for r in rdr:
            cur.execute("""
                INSERT INTO boundaries_kommune(kommune_kode, kommune_navn, geom)
                VALUES (%s, %s, ST_GeomFromText(%s, 4326))
                ON CONFLICT (kommune_kode) DO NOTHING;
            """, (r['kommune_kode'], r['kommune_navn'], r['wkt']))
    conn.commit()

def load_tenders():
    path = samples / "sample_tenders.csv"
    with open(path, newline='', encoding='utf-8') as f:
        rdr = csv.DictReader(f)
        for r in rdr:
            cur.execute("""
                INSERT INTO tenders(
                  tender_id, source, title, buyer_name, buyer_orgno, cpv_codes, procedure,
                  estimated_value_dkk, currency, date_published, date_deadline, place_raw,
                  kommune_kode, kommune_navn, geom, notice_url, lot_count, is_framework
                ) VALUES (
                  %(tender_id)s, %(source)s, %(title)s, %(buyer_name)s, %(buyer_orgno)s,
                  %(cpv_codes)s, %(procedure)s, %(estimated_value_dkk)s, %(currency)s,
                  %(date_published)s, %(date_deadline)s, %(place_raw)s, %(kommune_kode)s,
                  %(kommune_navn)s,
                  CASE WHEN %(lon)s IS NOT NULL AND %(lat)s IS NOT NULL
                       THEN ST_SetSRID(ST_MakePoint(%(lon)s, %(lat)s), 4326)
                  END,
                  %(notice_url)s, %(lot_count)s, %(is_framework)s
                )
                ON CONFLICT (tender_id) DO NOTHING;
            """, r)
    conn.commit()

def load_metrics():
    path = samples / "sample_metrics.csv"
    with open(path, newline='', encoding='utf-8') as f:
        rdr = csv.DictReader(f)
        for r in rdr:
            cur.execute("""
                INSERT INTO metrics(window_label, level, ref_code, ref_name, date_generated,
                                    tender_count, total_value_dkk, avg_value_dkk)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """, (r['window_label'], r['level'], r['ref_code'], r['ref_name'],
                    r['date_generated'], r['tender_count'], r['total_value_dkk'], r['avg_value_dkk']))
    conn.commit()

if __name__ == "__main__":
    load_boundaries()
    load_tenders()
    load_metrics()
    print("Loaded sample data into barometer DB.")
