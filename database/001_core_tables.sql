BEGIN;

CREATE TABLE datasets (

    dataset_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    file_name VARCHAR(255) NOT NULL,

    storage_key TEXT NOT NULL UNIQUE,

    row_count BIGINT NOT NULL
        CHECK (row_count >= 0),

    column_count INTEGER NOT NULL
        CHECK (column_count >= 0),

    uploaded_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP

);


CREATE TABLE analysis_runs (

    run_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    dataset_id BIGINT NOT NULL,

    status VARCHAR(20) NOT NULL
        DEFAULT 'pending',

    parameters JSONB NOT NULL
        DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    started_at TIMESTAMPTZ,

    finished_at TIMESTAMPTZ,

    CONSTRAINT fk_analysis_dataset

        FOREIGN KEY (dataset_id)

        REFERENCES datasets(dataset_id)

        ON DELETE RESTRICT,

    CONSTRAINT valid_analysis_status

        CHECK (
            status IN (
                'pending',
                'running',
                'completed',
                'failed'
            )
        )

);

COMMIT;