BEGIN;

CREATE TABLE quality_reports (

    report_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    run_id BIGINT NOT NULL UNIQUE
        REFERENCES analysis_runs(run_id)
        ON DELETE RESTRICT,

    overall_score NUMERIC(5,2) NOT NULL
        CHECK (overall_score BETWEEN 0 AND 100),

    completeness NUMERIC(5,2) NOT NULL
        CHECK (completeness BETWEEN 0 AND 100),

    uniqueness NUMERIC(5,2) NOT NULL
        CHECK (uniqueness BETWEEN 0 AND 100),

    validity NUMERIC(5,2) NOT NULL
        CHECK (validity BETWEEN 0 AND 100),

    consistency NUMERIC(5,2) NOT NULL
        CHECK (consistency BETWEEN 0 AND 100),

    profile_data JSONB NOT NULL
        DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP

);
CREATE TABLE validation_issues (

    issue_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    run_id BIGINT NOT NULL
        REFERENCES analysis_runs(run_id)
        ON DELETE RESTRICT,

    issue_type VARCHAR(100) NOT NULL,

    column_name VARCHAR(255),

    affected_count BIGINT NOT NULL
        CHECK (affected_count >= 0),

    message TEXT NOT NULL,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP

);
CREATE TABLE anomalies (

    anomaly_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    run_id BIGINT NOT NULL
        REFERENCES analysis_runs(run_id)
        ON DELETE RESTRICT,

    row_position BIGINT NOT NULL
        CHECK (row_position >= 0),

    methods TEXT[] NOT NULL
        CHECK (cardinality(methods) BETWEEN 1 AND 3),

    evidence JSONB NOT NULL
        CHECK (jsonb_typeof(evidence) = 'array'),

    review_priority VARCHAR(20) NOT NULL
        CHECK (
            review_priority IN (
                'low',
                'medium',
                'high'
            )
        ),

    status VARCHAR(30) NOT NULL
        DEFAULT 'pending_review'
        CHECK (
            status IN (
                'pending_review',
                'confirmed',
                'dismissed'
            )
        ),

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (run_id, row_position)

);
CREATE TABLE cleaning_recommendations (

    recommendation_id BIGINT
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    issue_id BIGINT NOT NULL
        REFERENCES validation_issues(issue_id)
        ON DELETE RESTRICT,

    suggested_action VARCHAR(100) NOT NULL,

    reason TEXT NOT NULL,

    status VARCHAR(20) NOT NULL
        DEFAULT 'pending'
        CHECK (
            status IN (
                'pending',
                'approved',
                'rejected'
            )
        ),

    reviewed_by VARCHAR(255),

    reviewed_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CHECK (
        (status = 'pending'
            AND reviewed_by IS NULL
            AND reviewed_at IS NULL)
        OR
        (status IN ('approved', 'rejected')
            AND reviewed_by IS NOT NULL
            AND reviewed_at IS NOT NULL)
    )

);
CREATE TABLE audit_logs (

    audit_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    recommendation_id BIGINT NOT NULL
        REFERENCES cleaning_recommendations(
            recommendation_id
        )
        ON DELETE RESTRICT,

    action VARCHAR(100) NOT NULL,

    status VARCHAR(40) NOT NULL,

    affected_count BIGINT
        CHECK (affected_count >= 0),

    details TEXT,

    executed_by VARCHAR(255),

    executed_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP

);

COMMIT;