# January 2025 results

## Data quality
- Raw rows: 3,475,226
- Clean rows: 3,473,153
- Rejected rows: 2,073 (22 outside month, 2,051 invalid times)
- Exact duplicate rows: 0

## Warehouse
- fact_trips rows: 3,473,153 (one row per trip)
- Busiest day (avg trips): Thursday, 122,770
- Quietest day (avg trips): Monday, 90,896
- Day-of-week query time: 13.9 seconds
## February 2025
- Raw 3,577,543 | clean 3,572,348 | rejected 5,195
- fact_trips after both months: 7,045,501 rows
- Backfill test: reloaded January after February, counts unchanged
