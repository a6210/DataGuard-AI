SELECT
    run_id,

    parameters ->> 'contamination'
        AS contamination

FROM analysis_runs;