
import argparse
import json
from pathlib import Path
import pandas as pd
import numpy as np

COLUMNS = ['transaction_id', 'transaction_date', 'transaction_time',
           'transaction_qty', 'store_id', 'store_location', 'product_id',
           'unit_price', 'product_category', 'product_type', 'product_detail']
TEXT = ['store_location', 'product_category', 'product_type', 'product_detail']
INTEGERS = ['transaction_id', 'transaction_qty', 'store_id', 'product_id']

def require(condition, message):
    if not condition:
        raise ValueError(message)

def reconcile(df):
    # This dataset uses at most two decimal places. Verify before using cents.
    price = pd.to_numeric(df['unit_price'], errors='raise')
    qty = pd.to_numeric(df['transaction_qty'], errors='raise')
    require(np.isfinite(price).all() and np.isfinite(qty).all(), 'Non-finite price/quantity')
    require(np.isclose(price * 100, np.rint(price * 100), rtol=0, atol=1e-8).all(),
            'Price has more than two decimal places; review monetary precision')
    require((qty % 1 == 0).all(), 'Non-integer quantity')
    cents = np.rint(price * 100).astype('int64')
    return {'rows': len(df), 'columns': len(df.columns),
            'unique_transaction_ids': int(df['transaction_id'].nunique()),
            'total_quantity': int(qty.sum()),
            'revenue_in_hundredths': int((qty.astype('int64') * cents).sum())}

def mapping_conflicts(df):
    stores = df.groupby('store_id')['store_location'].nunique()
    products = df.groupby('product_id')[['product_category','product_type','product_detail']].nunique()
    return {'store_ids': int((stores > 1).sum()),
            'product_ids': int(products.gt(1).any(axis=1).sum())}

def clean(raw):
    df = raw.copy(deep=True)
    require(len(df) > 0, 'Empty dataset')
    require(list(df.columns) == COLUMNS, 'Unexpected schema; review column names and order')
    missing = df.isna().sum().astype(int).to_dict()
    full_duplicates = int(df.duplicated().sum())
    duplicate_ids = int(df['transaction_id'].duplicated().sum())
    require(sum(missing.values()) == 0, f'Missing values: {missing}; review before cleaning')
    require(full_duplicates == 0 and duplicate_ids == 0, 'Duplicate rows/IDs: investigate before deleting')
    before = reconcile(raw)

    # Normalize numeric types, without silently coercing invalid values to null.
    for col in INTEGERS:
        num = pd.to_numeric(df[col], errors='raise')
        require(np.isfinite(num).all() and (num % 1 == 0).all() and (num > 0).all(),
                f'Invalid positive integer in {col}')
        df[col] = num.astype('int64')
    df['unit_price'] = pd.to_numeric(df['unit_price'], errors='raise')
    require(df['unit_price'].gt(0).all(), 'Non-positive price: verify returns/discount policy')
    date = pd.to_datetime(df['transaction_date'], errors='raise')
    require(date.eq(date.dt.normalize()).all(), 'Unexpected time in transaction_date')
    df['transaction_date'] = date.dt.strftime('%Y-%m-%d')
    # Excel time objects become HH:MM:SS; reject unexpected representations.
    source_time = df['transaction_time']

    if pd.api.types.is_datetime64_any_dtype(source_time):
        times = source_time.dt.strftime('%H:%M:%S')
    else:
        times = source_time.astype('string')

    require(
        times.str.fullmatch(
            r'(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d',
            na=False
        ).all(),
        'Invalid time format'
    )

    df['transaction_time'] = times

    conflicts_before = mapping_conflicts(df)
    changed = {}
    whitespace_rows = pd.Series(False, index=df.index)
    for col in TEXT:
        require(df[col].map(lambda value: isinstance(value, str)).all(), f'Non-text value in {col}')
        original = df[col].astype('string')
        trimmed = original.str.strip()
        require(~trimmed.str.casefold().isin(['', 'n/a', 'na', 'null', 'none', 'nan']).any(),
                f'Blank or possible missing marker in {col}; review before cleaning')
        changed[col] = int(original.ne(trimmed).sum())
        whitespace_rows |= original.ne(trimmed)
        df[col] = trimmed

    conflicts_after = mapping_conflicts(df)
    require(sum(conflicts_after.values()) == 0, f'Inconsistent ID mapping: {conflicts_after}')
    require(not df.isna().any().any() and not df['transaction_id'].duplicated().any(), 'Post-clean null/duplicate ID')
    require(all(df[c].eq(df[c].str.strip()).all() for c in TEXT), 'Post-clean whitespace')
    after = reconcile(df)
    require(before == after, 'Reconciliation failed: row count, IDs, quantity or revenue changed')
    require(raw['transaction_id'].tolist() == df['transaction_id'].tolist(), 'Transaction IDs/order changed')
    for c in ['transaction_qty','unit_price','store_id','product_id']:
        require(pd.to_numeric(raw[c]).eq(df[c]).all(), f'Unexpected numeric change: {c}')
    ids = df['transaction_id']
    # Diagnostics only: gaps and price variation do not prove errors.
    report = {'before': before, 'after': after, 'missing_by_column': missing,
              'full_duplicate_rows': full_duplicates, 'duplicate_transaction_ids': duplicate_ids,
              'whitespace_changes_by_column': changed, 'rows_with_whitespace_changes': int(whitespace_rows.sum()),
              'mapping_conflicts_before': conflicts_before, 'mapping_conflicts_after': conflicts_after,
              'id_min': int(ids.min()), 'id_max': int(ids.max()),
              'id_gaps': int(ids.max()-ids.min()+1-ids.nunique()),
              'date_min': df['transaction_date'].min(), 'date_max': df['transaction_date'].max(),
              'quantity_min': int(df['transaction_qty'].min()), 'quantity_max': int(df['transaction_qty'].max()),
              'price_min': float(df['unit_price'].min()), 'price_max': float(df['unit_price'].max()),
              'highest_price_products': df.loc[df['unit_price'].eq(df['unit_price'].max()), ['product_id','product_detail','unit_price']].drop_duplicates().to_dict('records'),
              'products_with_multiple_prices': int(df.groupby('product_id')['unit_price'].nunique().gt(1).sum()),
              'rows_removed': 0, 'rows_added': 0, 'status': 'PASS'}
    return df, report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=Path('data/raws/Coffee Shop Sales.xlsx'))
    parser.add_argument('--output', type=Path, default=Path('data/processed/cleaned_sales.csv'))
    args = parser.parse_args()
    require(args.input.resolve() != args.output.resolve() and args.output.suffix.lower() == '.csv', 'Output must be a separate CSV')
    raw = pd.read_excel(args.input, sheet_name='Transactions', keep_default_na=False)
    print('Raw shape:', raw.shape)
    raw.info()
    df, report = clean(raw)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, index=False, encoding='utf-8', float_format='%.2f')
    # Re-read persisted CSV: ensure the file is usable, not only the in-memory frame.
    exported = pd.read_csv(args.output, keep_default_na=False)
    require(reconcile(exported) == report['after'], 'Export reconciliation failed')
    pd.testing.assert_frame_equal(df, exported, check_dtype=False)
    report['csv_roundtrip'] = 'PASS'
    report_path = args.output.with_name('cleaning_report.json')
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print('Saved:', args.output, report_path)

if __name__ == '__main__':
    main()
