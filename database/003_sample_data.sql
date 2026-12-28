BEGIN;

INSERT INTO datasets (
    file_name,
    storage_key,
    row_count,
    column_count
)

VALUES

    ('customers.csv',
     'raw/demo/sql/customers.csv',
     5000, 8),

    ('sales.csv',
     'raw/demo/sql/sales.csv',
     10000, 12),

    ('transactions.csv',
     'raw/demo/sql/transactions.csv',
     20000, 10);


INSERT INTO analysis_runs (
    dataset_id,
    status,
    parameters,
    created_at,
    started_at,
    finished_at
)

SELECT
    d.dataset_id,
    v.status,
    jsonb_build_object(
        'demo_run', v.run_name,
        'contamination', 0.05
    ),
    v.run_date,
    v.run_date,
    v.run_date + INTERVAL '1 minute'

FROM (
    VALUES

        ('customers.csv', 'customers_initial',
         'completed', '2026-01-01 10:00:00+00'::timestamptz),

        ('customers.csv', 'customers_recheck',
         'completed', '2026-01-02 10:00:00+00'::timestamptz),

        ('sales.csv', 'sales_initial',
         'completed', '2026-01-01 10:00:00+00'::timestamptz),

        ('transactions.csv', 'transactions_initial',
         'completed', '2026-01-01 10:00:00+00'::timestamptz)

) AS v(file_name, run_name, status, run_date)

JOIN datasets d
    ON d.storage_key = 'raw/demo/sql/' || v.file_name;

INSERT INTO quality_reports (
    run_id,
    overall_score,
    completeness,
    uniqueness,
    validity,
    consistency
)

SELECT
    ar.run_id,
    v.overall,
    v.completeness,
    v.uniqueness,
    v.validity,
    v.consistency

FROM (
    VALUES
        ('customers_initial', 72, 70, 80, 68, 70),
        ('customers_recheck', 91, 95, 92, 88, 89),
        ('sales_initial', 85, 90, 85, 80, 85),
        ('transactions_initial', 60, 65, 70, 55, 50)

) AS v(
    run_name,
    overall,
    completeness,
    uniqueness,
    validity,
    consistency
)

JOIN analysis_runs ar
    ON ar.parameters ->> 'demo_run' = v.run_name

JOIN datasets d
    ON d.dataset_id = ar.dataset_id

WHERE d.storage_key LIKE 'raw/demo/sql/%';

INSERT INTO validation_issues (
    run_id,
    issue_type,
    column_name,
    affected_count,
    message
)

SELECT
    ar.run_id,
    v.issue_type,
    v.column_name,
    v.affected_count,
    v.message

FROM (
    VALUES

        ('customers_initial',
         'missing_values', 'age', 500,
         'Missing customer ages'),

        ('customers_initial',
         'invalid_format', 'email', 150,
         'Invalid email formats'),

        ('customers_recheck',
         'missing_values', 'age', 50,
         'Remaining missing ages'),

        ('sales_initial',
         'duplicate_rows', NULL, 200,
         'Duplicate sales records'),

        ('transactions_initial',
         'invalid_type', 'amount', 750,
         'Invalid transaction amounts'),

        ('transactions_initial',
         'missing_values', 'payment_method', 1200,
         'Missing payment methods')

) AS v(
    run_name,
    issue_type,
    column_name,
    affected_count,
    message
)

JOIN analysis_runs ar
    ON ar.parameters ->> 'demo_run' = v.run_name

JOIN datasets d
    ON d.dataset_id = ar.dataset_id

WHERE d.storage_key LIKE 'raw/demo/sql/%';

INSERT INTO anomalies (
    run_id,
    row_position,
    methods,
    evidence,
    review_priority
)

SELECT
    ar.run_id,
    v.row_position,
    v.methods,
    v.evidence,
    v.priority

FROM (
    VALUES

        (
            'customers_initial',
            100,
            ARRAY['IQR', 'Z-score'],
            '[{"method":"IQR","column":"age","value":150},
              {"method":"Z-score","column":"age","z_score":4.2}]'::jsonb,
            'medium'
        ),

        (
            'transactions_initial',
            250,
            ARRAY['IQR', 'Z-score', 'Isolation Forest'],
            '[{"method":"IQR","value":95000},
              {"method":"Z-score","z_score":6.5},
              {"method":"Isolation Forest","anomaly_score":-0.23}]'::jsonb,
            'high'
        ),

        (
            'sales_initial',
            80,
            ARRAY['Isolation Forest'],
            '[{"method":"Isolation Forest","anomaly_score":-0.12}]'::jsonb,
            'low'
        )

) AS v(
    run_name,
    row_position,
    methods,
    evidence,
    priority
)

JOIN analysis_runs ar
    ON ar.parameters ->> 'demo_run' = v.run_name

JOIN datasets d
    ON d.dataset_id = ar.dataset_id

WHERE d.storage_key LIKE 'raw/demo/sql/%';

INSERT INTO cleaning_recommendations (
    issue_id,
    suggested_action,
    reason
)

SELECT
    vi.issue_id,

    CASE
        WHEN vi.issue_type = 'duplicate_rows'
            THEN 'remove_duplicate_rows'

        WHEN vi.issue_type = 'missing_values'
             AND vi.column_name = 'age'
            THEN 'fill_with_median'

        ELSE 'manual_review'
    END,

    'Sample recommendation for SQL practice'

FROM validation_issues vi

JOIN analysis_runs ar
    ON vi.run_id = ar.run_id

JOIN datasets d
    ON ar.dataset_id = d.dataset_id

WHERE d.storage_key LIKE 'raw/demo/sql/%';

COMMIT;


