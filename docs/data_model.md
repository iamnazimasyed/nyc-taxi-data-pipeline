# Data model (PostgreSQL star schema)

## Fact table: fact_trips
- **Grain:** one row per cleaned taxi trip
- Measures: trip_distance, fare_amount, tip_amount, total_amount
- Keys: pickup_date -> dim_date, payment_type_id -> dim_payment_type,
  pickup_location_id and dropoff_location_id -> dim_location
- Negative fares, zero distances and zero passengers are kept and flagged in
  yellow_trips; rejected rows (wrong month, invalid times) are not loaded

## Dimensions
| Table | Grain | Key |
|---|---|---|
| dim_date | one row per calendar day (all of 2025) | date_id |
| dim_payment_type | one row per payment type code | payment_type_id |
| dim_location | one row per TLC taxi zone (265) | location_id |

## Staging: yellow_trips
- Cleaned trips plus quality flags and a source_month column
- Each month is loaded by deleting that month's rows and inserting them again
  in one transaction, so reruns and backfills do not create duplicates

## Known simplifications
- dim_location is used for both pickup and drop-off (no separate role tables)
- No slowly changing dimensions are used; all dimensions are static lookups
- pickup_location_id and dropoff_location_id are not enforced as foreign keys