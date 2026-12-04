
# Index Performance Analysis

## Objective
To understand how indexing affects query execution performance in PostgreSQL.

## Index Created
- Index name: idx_vendor_payments_vendor_id
- Table: vendor_payments
- Indexed column: vendor_id

## Query Used
```sql
EXPLAIN ANALYZE
SELECT *
FROM vendor_payments
WHERE vendor_id = 'V001';
```

## Performance Comparison

The query execution plan was checked before and after creating the index.

The PostgreSQL query planner decides whether to use a sequential scan or an index scan based on estimated query cost.

Since the vendor_payments table contains only 30 records, PostgreSQL may choose a sequential scan even when the index exists.

## Conclusion

Indexing can improve data retrieval performance, especially for larger tables. For small tables, a sequential scan may be more efficient.
