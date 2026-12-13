DROP TABLE IF EXISTS fact_trips, dim_payment_type, dim_date;

CREATE TABLE dim_payment_type (
    payment_type_id int PRIMARY KEY,
    payment_name text NOT NULL
);
INSERT INTO dim_payment_type VALUES
(0,'Flex Fare'), (1,'Credit card'), (2,'Cash'), (3,'No charge'),
(4,'Dispute'), (5,'Unknown'), (6,'Voided trip');

CREATE TABLE dim_date (
    date_id date PRIMARY KEY,
    day_name text,
    is_weekend boolean
);
INSERT INTO dim_date
SELECT d::date, to_char(d, 'FMDay'), extract(isodow FROM d) >= 6
FROM generate_series(DATE '2025-01-01', DATE '2025-01-31', INTERVAL '1 day') AS d;

CREATE TABLE fact_trips (
    trip_id bigserial PRIMARY KEY,
    pickup_date date REFERENCES dim_date,
    payment_type_id int REFERENCES dim_payment_type,
    pickup_location_id int,
    dropoff_location_id int,
    trip_distance numeric,
    fare_amount numeric,
    tip_amount numeric,
    total_amount numeric
);
INSERT INTO fact_trips (pickup_date, payment_type_id, pickup_location_id,
    dropoff_location_id, trip_distance, fare_amount, tip_amount, total_amount)
SELECT tpep_pickup_datetime::date, payment_type, pulocationid,
    dolocationid, trip_distance, fare_amount, tip_amount, total_amount
FROM yellow_trips;

SELECT count(*) FROM fact_trips;