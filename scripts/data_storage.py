"""Validate a cleaned Coffee Sales CSV and load it into local PostgreSQL.
Run from any directory. No passwords in source code. No automatic deletion.
"""
import argparse
import csv
from datetime import date, time
from decimal import Decimal
from getpass import getpass
import hashlib
import json
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
COLUMNS = ['transaction_id', 'transaction_date', 'transaction_time',
           'transaction_qty', 'store_id', 'store_location', 'product_id',
           'unit_price', 'product_category', 'product_type', 'product_detail']


def validate_csv(path, report_path):
    """Independent source reconciliation using integer hundredths, not floats."""
    report = json.loads(report_path.read_text(encoding='utf-8'))
    if report.get('status') != 'PASS' or report.get('csv_roundtrip') != 'PASS':
        raise ValueError('Cleaning report is not PASS')
    ids, stores, products = set(), {}, {}
    rows = quantity = revenue = 0
    first_date = last_date = None
    with path.open(encoding='utf-8-sig', newline='') as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != COLUMNS:
            raise ValueError('Unexpected CSV header or order')
        for row in reader:
            try:
                if None in row or any(v is None or not v.strip() for v in row.values()):
                    raise ValueError('Blank, missing or extra field')
                for key in ('transaction_id', 'transaction_qty', 'store_id', 'product_id'):
                    if not re.fullmatch(r'[0-9]+', row[key]) or not 0 < int(row[key]) <= 2147483647:
                        raise ValueError(f'Invalid integer: {key}')
                tid, qty, sid, pid = (int(row[k]) for k in ('transaction_id', 'transaction_qty', 'store_id', 'product_id'))
                if tid in ids:
                    raise ValueError('Duplicate transaction ID')
                if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', row['transaction_date']):
                    raise ValueError('Invalid date format')
                d = date.fromisoformat(row['transaction_date'])
                if not re.fullmatch(r'\d{2}:\d{2}:\d{2}', row['transaction_time']):
                    raise ValueError('Invalid time format')
                time.fromisoformat(row['transaction_time'])
                if not re.fullmatch(r'[0-9]{1,10}(?:\.[0-9]{1,2})?', row['unit_price']):
                    raise ValueError('Invalid price format or precision')
                price = Decimal(row['unit_price'])
                if price <= 0:
                    raise ValueError('Non-positive price')
                for key in ('store_location', 'product_category', 'product_type', 'product_detail'):
                    if row[key] != row[key].strip():
                        raise ValueError(f'Untrimmed text: {key}')
                product = tuple(row[k] for k in ('product_category', 'product_type', 'product_detail'))
                if stores.setdefault(sid, row['store_location']) != row['store_location'] or products.setdefault(pid, product) != product:
                    raise ValueError('Conflicting dimension mapping')
                ids.add(tid)
                rows += 1
                quantity += qty
                revenue += qty * int(price * 100)
                first_date = d if first_date is None else min(first_date, d)
                last_date = d if last_date is None else max(last_date, d)
            except (ValueError, ArithmeticError) as exc:
                raise ValueError(f'CSV line {reader.line_num}: {exc}') from exc
    if not rows:
        raise ValueError('Empty CSV')
    metrics = dict(rows=rows, columns=len(COLUMNS), unique_transaction_ids=len(ids),
                   total_quantity=quantity, revenue_in_hundredths=revenue)
    if metrics != report.get('after'):
        raise ValueError(f'CSV does not match cleaning report: {metrics}')
    return dict(**metrics, stores=len(stores), products=len(products),
                date_min=first_date.isoformat(), date_max=last_date.isoformat())


def load_database(args, expected, digest):
    import psycopg
    from psycopg import sql

    password = os.environ.get('PGPASSWORD')
    if password is None:
        password = getpass('PostgreSQL password (input hidden): ')
    params = dict(host=args.host, port=args.port, user=args.user, password=password, connect_timeout=10)
    # CREATE DATABASE cannot run inside a transaction. Only create if absent.
    with psycopg.connect(dbname='postgres', autocommit=True, **params) as admin:
        with admin.cursor() as cur:
            cur.execute('SELECT 1 FROM pg_database WHERE datname = %s', (args.database,))
            if cur.fetchone() is None:
                cur.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(args.database)))
                print('Created database:', args.database)
    with psycopg.connect(dbname=args.database, **params) as conn:
        with conn.cursor() as cur:
            # Serialize runs of this project; all schema/load checks are atomic.
            cur.execute('SELECT pg_advisory_xact_lock(43192761)')
            for statement in args.schema.read_text(encoding='utf-8').split(';'):
                if statement.strip():
                    cur.execute(statement)
            cur.execute('''CREATE TEMP TABLE staging_sales (
                transaction_id INTEGER PRIMARY KEY, transaction_date DATE NOT NULL,
                transaction_time TIME(0) NOT NULL, transaction_qty INTEGER NOT NULL,
                store_id INTEGER NOT NULL, store_location TEXT NOT NULL,
                product_id INTEGER NOT NULL, unit_price NUMERIC(12,2) NOT NULL,
                product_category TEXT NOT NULL, product_type TEXT NOT NULL,
                product_detail TEXT NOT NULL
            ) ON COMMIT DROP''')
            # COPY is faster than inserting individual CSV rows.
            loaded_hash = hashlib.sha256()
            with args.input.open('rb') as source:
                with cur.copy('COPY staging_sales FROM STDIN WITH (FORMAT CSV, HEADER TRUE, ENCODING \'UTF8\')') as copy:
                    while chunk := source.read(1024 * 1024):
                        loaded_hash.update(chunk)
                        copy.write(chunk)
            if loaded_hash.hexdigest() != digest:
                raise ValueError('CSV changed during import')
            # Lock target tables against other writers while checking and loading.
            cur.execute('LOCK TABLE coffee_sales.stores, coffee_sales.products, coffee_sales.transactions IN SHARE ROW EXCLUSIVE MODE')
            cur.execute('''SELECT (SELECT count(*) FROM coffee_sales.stores),
                           (SELECT count(*) FROM coffee_sales.products),
                           (SELECT count(*) FROM coffee_sales.transactions)''')
            existing = cur.fetchone()
            if existing == (0, 0, 0):
                cur.execute('''INSERT INTO coffee_sales.stores
                    SELECT DISTINCT store_id, store_location FROM staging_sales''')
                cur.execute('''INSERT INTO coffee_sales.products
                    SELECT DISTINCT product_id, product_category, product_type, product_detail FROM staging_sales''')
                cur.execute('''INSERT INTO coffee_sales.transactions
                    (transaction_id, transaction_date, transaction_time, transaction_qty, store_id, product_id, unit_price)
                    SELECT transaction_id, transaction_date, transaction_time, transaction_qty, store_id, product_id, unit_price
                    FROM staging_sales''')
                mode = 'IMPORTED'
            else:
                mode = 'ALREADY_PRESENT'  # only succeeds if the complete data matches below
            cols = ', '.join(COLUMNS)
            cur.execute(f'''SELECT EXISTS (
                (SELECT {cols} FROM staging_sales EXCEPT ALL SELECT {cols} FROM coffee_sales.v_sales)
                UNION ALL
                (SELECT {cols} FROM coffee_sales.v_sales EXCEPT ALL SELECT {cols} FROM staging_sales)
            )''')
            if cur.fetchone()[0]:
                raise ValueError('Database rows differ from CSV. No existing data was deleted or overwritten.')
            cur.execute('''SELECT count(*), count(DISTINCT transaction_id), sum(transaction_qty),
                          sum(transaction_qty * unit_price * 100), min(transaction_date), max(transaction_date)
                          FROM coffee_sales.transactions''')
            rows, unique_ids, qty, rev, first, last = cur.fetchone()
            cur.execute('''SELECT (SELECT count(*) FROM coffee_sales.stores),
                           (SELECT count(*) FROM coffee_sales.products)''')
            stores, products = cur.fetchone()
            actual = dict(rows=rows, columns=len(COLUMNS), unique_transaction_ids=unique_ids,
                          total_quantity=qty, revenue_in_hundredths=int(rev or 0), stores=stores,
                          products=products, date_min=first.isoformat() if first else None,
                          date_max=last.isoformat() if last else None)
            if actual != expected:
                raise ValueError(f'Database reconciliation failed: {actual}')
        # Context manager commits only after every check succeeds; otherwise rolls back.
    return dict(status='PASS', mode=mode, database=args.database, schema='coffee_sales',
                csv_sha256=digest, source=expected, database_metrics=actual,
                full_row_comparison='PASS', revenue=str(Decimal(actual['revenue_in_hundredths']) / 100))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', type=Path, default=ROOT/'data/processed/cleaned_sales.csv')
    p.add_argument('--cleaning-report', type=Path, default=None)
    p.add_argument('--schema', type=Path, default=ROOT/'sql/schema.sql')
    p.add_argument('--output', type=Path, default=None)
    p.add_argument('--host', default=os.environ.get('PGHOST', 'localhost'))
    p.add_argument('--port', type=int, default=int(os.environ.get('PGPORT', '5432')))
    p.add_argument('--user', default=os.environ.get('PGUSER', 'postgres'))
    p.add_argument('--database', default='coffee_sales_db')
    p.add_argument('--validate-only', action='store_true', help='Validate source without PostgreSQL')
    args = p.parse_args()
    args.cleaning_report = args.cleaning_report or args.input.with_name('cleaning_report.json')
    args.output = args.output or args.input.with_name('storage_report.json')
    if args.output.resolve() in {args.input.resolve(), args.cleaning_report.resolve(), args.schema.resolve()}:
        p.error('Output report must be separate from input files')
    digest = hashlib.sha256(args.input.read_bytes()).hexdigest()
    expected = validate_csv(args.input, args.cleaning_report)
    if hashlib.sha256(args.input.read_bytes()).hexdigest() != digest:
        raise ValueError('CSV changed during validation')
    print('Source validation: PASS')
    print(json.dumps(expected, indent=2))
    if args.validate_only:
        print('Database not contacted (--validate-only).')
        return
    if not args.schema.is_file():
        raise FileNotFoundError(f'Schema not found: {args.schema}')
    report = load_database(args, expected, digest)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
    print('Saved:', args.output)


if __name__ == '__main__':
    main()
