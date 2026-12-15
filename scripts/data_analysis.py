"""Step 05: read-only SQL analytics, independent Pandas reference, CSV exports."""
import argparse
from getpass import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KEYS = {'kpi_summary': [], 'monthly_sales': ['month'], 'product_sales': ['product_id'],
        'store_sales': ['store_id'], 'hourly_sales': ['hour'], 'daypart_sales': ['daypart'],
        'monthly_store_sales': ['month','store_id'], 'category_sales': ['product_category'],
        'weekday_sales': ['weekday'], 'hourly_store_sales': ['store_id','hour']}


def load_source(path):
    df = pd.read_csv(path, keep_default_na=False)
    if df.empty or df.transaction_id.duplicated().any():
        raise ValueError('Empty source or duplicate transaction IDs')
    df['date'] = pd.to_datetime(df.transaction_date, format='%Y-%m-%d', errors='raise')
    df['month'] = df.date.dt.strftime('%Y-%m')
    df['hour'] = pd.to_datetime(df.transaction_time, format='%H:%M:%S', errors='raise').dt.hour
    df['weekday'] = df.date.dt.day_of_week + 1
    df['daypart'] = pd.cut(df.hour, [-1,5,11,16,23], labels=['Early (00-05)', 'Morning (06-11)', 'Afternoon (12-16)', 'Evening (17-23)']).astype(str)
    if not np.isclose(df.unit_price*100, np.rint(df.unit_price*100), rtol=0, atol=1e-8).all():
        raise ValueError('Unexpected price precision')
    df['cents'] = np.rint(df.unit_price*100).astype('int64') * df.transaction_qty
    # LAG below assumes complete consecutive observed months for this dataset.
    months = pd.PeriodIndex(sorted(df.month.unique()), freq='M')
    if list(months) != list(pd.period_range(months.min(), months.max(), freq='M')):
        raise ValueError('Missing month: review growth definition before continuing')
    return df


def reference(df):
    n, q, r = len(df), int(df.transaction_qty.sum()), int(df.cents.sum())/100
    selling_days = df.date.nunique()
    calendar_days = (df.date.max()-df.date.min()).days+1
    out = {'kpi_summary': pd.DataFrame([dict(transactions=n, quantity=q, revenue=r,
        avg_transaction_value=r/n, avg_quantity=q/n, avg_selling_price=r/q,
        selling_days=selling_days, calendar_days=calendar_days, avg_daily_revenue=r/selling_days,
        avg_daily_transactions=n/calendar_days, stores=df.store_id.nunique(), products=df.product_id.nunique())])}
    def aggregate(keys, **extra):
        result = df.groupby(keys, as_index=False, observed=True).agg(
            transactions=('transaction_id','nunique'), quantity=('transaction_qty','sum'),
            revenue=('cents','sum'), **extra)
        result['revenue'] = result.revenue/100
        return result
    monthly = aggregate(['month']).sort_values('month')
    monthly['avg_transaction_value'] = monthly.revenue/monthly.transactions
    prev_r, prev_n, prev_a = monthly.revenue.shift(), monthly.transactions.shift(), monthly.avg_transaction_value.shift()
    monthly['growth_pct'] = 100*(monthly.revenue-prev_r)/prev_r.replace(0,np.nan)
    monthly['revenue_change'] = monthly.revenue-prev_r
    monthly['transaction_effect'] = (monthly.transactions-prev_n)*(monthly.avg_transaction_value+prev_a)/2
    monthly['value_effect'] = (monthly.avg_transaction_value-prev_a)*(monthly.transactions+prev_n)/2
    out['monthly_sales'] = monthly
    out['product_sales'] = aggregate(['product_id','product_detail','product_category','product_type']).sort_values(['quantity','product_id'], ascending=[False,True])
    out['store_sales'] = aggregate(['store_id','store_location']).sort_values(['revenue','store_id'], ascending=[False,True])
    out['hourly_sales'] = aggregate(['hour'])
    out['daypart_sales'] = aggregate(['daypart'], observed_hours=('hour','nunique'))
    out['monthly_store_sales'] = aggregate(['month','store_id','store_location'])
    out['category_sales'] = aggregate(['product_category']).sort_values(['revenue','product_category'], ascending=[False,True])
    out['weekday_sales'] = aggregate(['weekday'], selling_days=('date','nunique'))
    out['hourly_store_sales'] = aggregate(['store_id','store_location','hour'])
    for key in ['store_sales','monthly_store_sales']:
        x=out[key]; x['avg_transaction_value']=x.revenue/x.transactions
    for key in ['product_sales','store_sales','category_sales']:
        x=out[key]; x['revenue_share_pct']=100*x.revenue/r
    x=out['weekday_sales']; x['avg_daily_revenue']=x.revenue/x.selling_days
    return out


def parse_queries(path):
    chunks = re.split(r'^-- name: (\w+)\s*$', path.read_text(encoding='utf-8'), flags=re.M)
    queries = dict(zip(chunks[1::2], chunks[2::2]))
    if set(queries) != set(KEYS) or len(chunks[1::2]) != len(KEYS):
        raise ValueError('SQL query names missing, duplicated or unexpected')
    return queries


def compare(name, actual, expected):
    if set(actual.columns) != set(expected.columns) or len(actual) != len(expected):
        raise ValueError(f'{name}: shape/schema mismatch')
    keys=KEYS[name]
    if keys:
        actual=actual.sort_values(keys).reset_index(drop=True)
        expected=expected.sort_values(keys).reset_index(drop=True)
    else:
        actual=actual.reset_index(drop=True); expected=expected.reset_index(drop=True)
    for col in expected:
        if pd.api.types.is_numeric_dtype(expected[col]):
            a=pd.to_numeric(actual[col], errors='raise').to_numpy(dtype=float, na_value=np.nan)
            b=expected[col].to_numpy(dtype=float, na_value=np.nan)
            # Counts and amounts in cents must be exact; ratios may have floating-point noise.
            if col=='revenue':
                ok=np.array_equal(np.rint(a*100),np.rint(b*100)) and np.isfinite(a).all() and np.isclose(a*100,np.rint(a*100),rtol=0,atol=1e-6).all()
            elif pd.api.types.is_integer_dtype(expected[col]):
                ok=np.array_equal(a,b)
            else:
                ok=np.allclose(a,b,rtol=0,atol=1e-6,equal_nan=True)
        else:
            ok=actual[col].astype(str).tolist()==expected[col].astype(str).tolist()
        if not ok:
            raise ValueError(f'{name}.{col}: SQL and Pandas mismatch')


def validate_reference(results):
    k=results['kpi_summary'].iloc[0]
    for name,x in results.items():
        for col in ['transactions','quantity','revenue']:
            if not np.isclose(x[col].sum(),k[col],rtol=0,atol=1e-6):
                raise ValueError(f'{name}: totals mismatch for {col}')
    m=results['monthly_sales'].iloc[1:]
    if not np.allclose(m.transaction_effect+m.value_effect,m.revenue_change,rtol=0,atol=1e-6):
        raise ValueError('Revenue decomposition mismatch')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,default=ROOT/'data/processed/cleaned_sales.csv')
    p.add_argument('--sql',type=Path,default=ROOT/'sql/analysis.sql')
    p.add_argument('--output',type=Path,default=None)
    p.add_argument('--csv-only',action='store_true',help='Pandas reference only; does not certify SQL')
    p.add_argument('--host',default=os.getenv('PGHOST','localhost'))
    p.add_argument('--port',type=int,default=int(os.getenv('PGPORT','5432')))
    p.add_argument('--user',default=os.getenv('PGUSER','postgres'))
    p.add_argument('--database',default='coffee_sales_db')
    a=p.parse_args()
    output=a.output or ROOT/'data/analysis'/('csv_reference' if a.csv_only else 'postgresql')
    df=load_source(a.input); expected=reference(df); validate_reference(expected)
    digest=hashlib.sha256(a.input.read_bytes()).hexdigest()
    storage=a.input.with_name('storage_report.json')
    if storage.is_file():
        report=json.loads(storage.read_text(encoding='utf-8'))
        if report.get('status')!='PASS' or report.get('csv_sha256')!=digest:
            raise ValueError('CSV differs from validated storage report')
    queries=parse_queries(a.sql)
    if a.csv_only:
        results=expected
        status='CSV_REFERENCE_ONLY'
    else:
        import psycopg
        password=os.getenv('PGPASSWORD')
        if password is None: password=getpass('PostgreSQL password (input hidden): ')
        results={}
        with psycopg.connect(host=a.host,port=a.port,user=a.user,password=password,dbname=a.database,connect_timeout=10) as conn:
            with conn.cursor() as cur:
                cur.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
                for name,query in queries.items():
                    cur.execute(query)
                    actual=pd.DataFrame(cur.fetchall(),columns=[c.name for c in cur.description])
                    compare(name,actual,expected[name]); results[name]=actual
                    print(f'{name}: SQL vs Pandas PASS ({len(actual)} rows)')
        status='PASS'
    output.mkdir(parents=True,exist_ok=True)
    for name,x in results.items():
        path=output/f'{name}.csv'
        if path.resolve()==a.input.resolve(): raise ValueError('Cannot overwrite source')
        x.to_csv(path,index=False,encoding='utf-8-sig')
    report=dict(status=status, mode='CSV_ONLY' if a.csv_only else 'POSTGRESQL', csv_sha256=digest,
                sql_vs_pandas='NOT_RUN' if a.csv_only else 'PASS', reference_reconciliation='PASS',
                query_rows={name:len(x) for name,x in results.items()})
    (output/'analysis_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2)); print('Saved:',output)

if __name__=='__main__': main()
