-- ═══════════════════════════════════════════════════════════
-- PRAGMA
-- ═══════════════════════════════════════════════════════════
PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- ═══════════════════════════════════════════════════════════
-- REFERENCE / CONFIG
-- ═══════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS instrument_types (
    id                  INTEGER PRIMARY KEY,
    name                TEXT NOT NULL UNIQUE,
    default_units       TEXT,
    default_tolerance   REAL,
    default_tol_unit    TEXT,
    icon_emoji          TEXT,
    sort_order          INTEGER DEFAULT 99
);

CREATE TABLE IF NOT EXISTS classification_types (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE,
    priority    INTEGER NOT NULL,
    color_hex   TEXT NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS cal_strategies (
    id                INTEGER PRIMARY KEY,
    code              TEXT NOT NULL UNIQUE,
    name              TEXT NOT NULL,
    description       TEXT,
    requires_interval INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS manufacturers (
    id              INTEGER PRIMARY KEY,
    name            TEXT NOT NULL UNIQUE,
    website         TEXT,
    support_contact TEXT
);

CREATE TABLE IF NOT EXISTS locations (
    id          INTEGER PRIMARY KEY,
    room_number TEXT,
    description TEXT NOT NULL,
    area        TEXT,
    building    TEXT DEFAULT 'Main'
);

CREATE TABLE IF NOT EXISTS cal_procedure_templates (
    id                  INTEGER PRIMARY KEY,
    instrument_type_id  INTEGER NOT NULL REFERENCES instrument_types(id),
    point_order         INTEGER NOT NULL,
    point_label         TEXT NOT NULL,
    span_percent        REAL NOT NULL,
    UNIQUE(instrument_type_id, point_order)
);

-- ═══════════════════════════════════════════════════════════
-- USERS & AUTH
-- ═══════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS roles (
    id                  INTEGER PRIMARY KEY,
    name                TEXT NOT NULL UNIQUE,
    display_name        TEXT NOT NULL,
    can_add_assets      INTEGER DEFAULT 0,
    can_approve_assets  INTEGER DEFAULT 0,
    can_perform_cal     INTEGER DEFAULT 0,
    can_approve_cal     INTEGER DEFAULT 0,
    can_manage_users    INTEGER DEFAULT 0,
    can_view_audit      INTEGER DEFAULT 0,
    can_edit_config     INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY,
    username        TEXT NOT NULL UNIQUE,
    email           TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    full_name       TEXT NOT NULL,
    role_id         INTEGER NOT NULL REFERENCES roles(id),
    department      TEXT,
    employee_id     TEXT,
    is_active       INTEGER DEFAULT 1,
    must_change_pw  INTEGER DEFAULT 1,
    last_login      TEXT,
    created_at      TEXT DEFAULT (datetime('now')),
    created_by      INTEGER REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS sessions (
    id          INTEGER PRIMARY KEY,
    user_id     INTEGER NOT NULL REFERENCES users(id),
    token       TEXT NOT NULL UNIQUE,
    ip_address  TEXT,
    user_agent  TEXT,
    created_at  TEXT DEFAULT (datetime('now')),
    expires_at  TEXT NOT NULL,
    is_active   INTEGER DEFAULT 1
);

-- ═══════════════════════════════════════════════════════════
-- ASSET HIERARCHY
-- ═══════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS business_units (
    id          INTEGER PRIMARY KEY,
    code        TEXT NOT NULL UNIQUE,
    name        TEXT NOT NULL,
    division    TEXT,
    site        TEXT,
    is_active   INTEGER DEFAULT 1,
    created_at  TEXT DEFAULT (datetime('now')),
    created_by  INTEGER REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS systems (
    id                  INTEGER PRIMARY KEY,
    business_unit_id    INTEGER NOT NULL REFERENCES business_units(id),
    system_number       TEXT NOT NULL,
    name                TEXT NOT NULL,
    system_type         TEXT,
    gmp_relevant        INTEGER DEFAULT 1,
    description         TEXT,
    is_active           INTEGER DEFAULT 1,
    created_at          TEXT DEFAULT (datetime('now')),
    created_by          INTEGER REFERENCES users(id),
    UNIQUE(business_unit_id, system_number)
);

CREATE TABLE IF NOT EXISTS equipment (
    id                  INTEGER PRIMARY KEY,
    system_id           INTEGER NOT NULL REFERENCES systems(id),
    tag                 TEXT NOT NULL UNIQUE,
    description         TEXT NOT NULL,
    equipment_type      TEXT,
    manufacturer_id     INTEGER REFERENCES manufacturers(id),
    model_number        TEXT,
    serial_number       TEXT,
    location_id         INTEGER REFERENCES locations(id),
    gmp_relevant        INTEGER DEFAULT 1,
    status              TEXT DEFAULT 'IN DESIGN',
    asset_number        TEXT,
    po_number           TEXT,
    installation_date   TEXT,
    commissioning_date  TEXT,
    notes               TEXT,
    is_active           INTEGER DEFAULT 1,
    created_at          TEXT DEFAULT (datetime('now')),
    updated_at          TEXT DEFAULT (datetime('now')),
    created_by          INTEGER REFERENCES users(id),
    updated_by          INTEGER REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS loops (
    id                      INTEGER PRIMARY KEY,
    equipment_id            INTEGER NOT NULL REFERENCES equipment(id),
    loop_id                 TEXT NOT NULL UNIQUE,
    description             TEXT NOT NULL,
    pid_tag                 TEXT,
    instrument_type_id      INTEGER REFERENCES instrument_types(id),
    classification_id       INTEGER REFERENCES classification_types(id),
    cal_strategy_id         INTEGER REFERENCES cal_strategies(id),
    interval_days           INTEGER,
    output_tolerance        REAL,
    output_tolerance_unit   TEXT,
    input_tolerance         REAL,
    input_tolerance_unit    TEXT,
    adjustment_threshold    REAL,
    engineering_units       TEXT,
    range_min               REAL,
    range_max               REAL,
    last_cal_date           TEXT,
    next_cal_due            TEXT,
    cal_status              TEXT DEFAULT 'Not Scheduled',
    approval_status         TEXT DEFAULT 'Pending',
    approved_by             INTEGER REFERENCES users(id),
    approved_at             TEXT,
    rejection_reason        TEXT,
    notes                   TEXT,
    is_active               INTEGER DEFAULT 1,
    created_at              TEXT DEFAULT (datetime('now')),
    updated_at              TEXT DEFAULT (datetime('now')),
    created_by              INTEGER REFERENCES users(id),
    updated_by              INTEGER REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS instruments (
    id                      INTEGER PRIMARY KEY,
    loop_id                 INTEGER REFERENCES loops(id),
    equipment_id            INTEGER REFERENCES equipment(id),
    instrument_uid          TEXT NOT NULL UNIQUE,
    pid_tag                 TEXT,
    description             TEXT NOT NULL,
    instrument_type_id      INTEGER REFERENCES instrument_types(id),
    manufacturer_id         INTEGER REFERENCES manufacturers(id),
    model_number            TEXT,
    serial_number           TEXT,
    firmware_version        TEXT,
    location_id             INTEGER REFERENCES locations(id),
    classification_id       INTEGER REFERENCES classification_types(id),
    cal_strategy_id         INTEGER REFERENCES cal_strategies(id),
    interval_days           INTEGER,
    output_tolerance        REAL,
    output_tolerance_unit   TEXT,
    input_tolerance         REAL,
    input_tolerance_unit    TEXT,
    adjustment_threshold    REAL,
    engineering_units       TEXT,
    range_min               REAL,
    range_max               REAL,
    last_cal_date           TEXT,
    next_cal_due            TEXT,
    cal_status              TEXT DEFAULT 'Not Scheduled',
    approval_status         TEXT DEFAULT 'Pending',
    approved_by             INTEGER REFERENCES users(id),
    approved_at             TEXT,
    rejection_reason        TEXT,
    notes                   TEXT,
    is_active               INTEGER DEFAULT 1,
    created_at              TEXT DEFAULT (datetime('now')),
    updated_at              TEXT DEFAULT (datetime('now')),
    created_by              INTEGER REFERENCES users(id),
    updated_by              INTEGER REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS test_instruments (
    id                  INTEGER PRIMARY KEY,
    test_instr_id       TEXT NOT NULL UNIQUE,
    description         TEXT NOT NULL,
    instrument_type_id  INTEGER REFERENCES instrument_types(id),
    manufacturer_id     INTEGER REFERENCES manufacturers(id),
    model_number        TEXT,
    serial_number       TEXT NOT NULL,
    nist_cert_number    TEXT,
    nist_cert_expiry    TEXT,
    uncertainty         TEXT,
    uncertainty_unit    TEXT,
    last_cal_date       TEXT,
    next_cal_due        TEXT,
    cal_status          TEXT DEFAULT 'Active',
    owned_by            TEXT DEFAULT 'Calibration Lab',
    notes               TEXT,
    is_active           INTEGER DEFAULT 1,
    created_at          TEXT DEFAULT (datetime('now')),
    updated_at          TEXT DEFAULT (datetime('now')),
    created_by          INTEGER REFERENCES users(id),
    updated_by          INTEGER REFERENCES users(id)
);

-- ═══════════════════════════════════════════════════════════
-- CALIBRATION
-- ═══════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS calibration_records (
    id                          INTEGER PRIMARY KEY,
    cal_number                  TEXT NOT NULL UNIQUE,
    loop_id                     INTEGER REFERENCES loops(id),
    instrument_id               INTEGER REFERENCES instruments(id),
    cal_type                    TEXT DEFAULT 'Scheduled',
    cal_date                    TEXT NOT NULL,
    technician_id               INTEGER NOT NULL REFERENCES users(id),
    test_instrument_id          INTEGER REFERENCES test_instruments(id),
    second_test_instrument_id   INTEGER REFERENCES test_instruments(id),
    ambient_temp_c              REAL,
    ambient_humidity_pct        REAL,
    environmental_notes         TEXT,
    adjustment_made             INTEGER DEFAULT 0,
    adjustment_description      TEXT,
    as_found_result             TEXT,
    as_left_result              TEXT,
    overall_result              TEXT,
    next_cal_due                TEXT,
    oot_deviation_number        TEXT,
    oot_impact_assessment       TEXT,
    technician_notes            TEXT,
    reviewed_by                 INTEGER REFERENCES users(id),
    reviewed_at                 TEXT,
    pdf_path                    TEXT,
    status                      TEXT DEFAULT 'Draft',
    created_at                  TEXT DEFAULT (datetime('now')),
    updated_at                  TEXT DEFAULT (datetime('now')),
    created_by                  INTEGER REFERENCES users(id),
    updated_by                  INTEGER REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS calibration_data_points (
    id                      INTEGER PRIMARY KEY,
    calibration_record_id   INTEGER NOT NULL REFERENCES calibration_records(id) ON DELETE CASCADE,
    point_order             INTEGER NOT NULL,
    point_label             TEXT NOT NULL,
    span_percent            REAL NOT NULL,
    nominal_value           REAL NOT NULL,
    as_found_value          REAL,
    as_found_error          REAL,
    as_found_error_pct      REAL,
    as_found_pass           INTEGER,
    as_left_value           REAL,
    as_left_error           REAL,
    as_left_error_pct       REAL,
    as_left_pass            INTEGER,
    UNIQUE(calibration_record_id, point_order)
);

-- ═══════════════════════════════════════════════════════════
-- AUDIT TRAIL
-- ═══════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS audit_log (
    id          INTEGER PRIMARY KEY,
    table_name  TEXT NOT NULL,
    record_id   INTEGER NOT NULL,
    action      TEXT NOT NULL,
    field_name  TEXT,
    old_value   TEXT,
    new_value   TEXT,
    changed_by  INTEGER NOT NULL REFERENCES users(id),
    changed_at  TEXT DEFAULT (datetime('now')),
    ip_address  TEXT,
    session_id  TEXT
);

-- ═══════════════════════════════════════════════════════════
-- SAVED REPORTS
-- ═══════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS saved_reports (
    id              INTEGER PRIMARY KEY,
    report_type     TEXT NOT NULL,
    report_name     TEXT NOT NULL,
    parameters_json TEXT,
    pdf_path        TEXT NOT NULL,
    file_size_kb    INTEGER,
    generated_by    INTEGER NOT NULL REFERENCES users(id),
    generated_at    TEXT DEFAULT (datetime('now'))
);

-- ═══════════════════════════════════════════════════════════
-- INDEXES
-- ═══════════════════════════════════════════════════════════

CREATE INDEX IF NOT EXISTS idx_instruments_loop       ON instruments(loop_id);
CREATE INDEX IF NOT EXISTS idx_instruments_status     ON instruments(cal_status);
CREATE INDEX IF NOT EXISTS idx_instruments_due        ON instruments(next_cal_due);
CREATE INDEX IF NOT EXISTS idx_instruments_approval   ON instruments(approval_status);
CREATE INDEX IF NOT EXISTS idx_loops_equipment        ON loops(equipment_id);
CREATE INDEX IF NOT EXISTS idx_loops_due              ON loops(next_cal_due);
CREATE INDEX IF NOT EXISTS idx_loops_status           ON loops(cal_status);
CREATE INDEX IF NOT EXISTS idx_loops_approval         ON loops(approval_status);
CREATE INDEX IF NOT EXISTS idx_equipment_system       ON equipment(system_id);
CREATE INDEX IF NOT EXISTS idx_cal_records_loop       ON calibration_records(loop_id);
CREATE INDEX IF NOT EXISTS idx_cal_records_instrument ON calibration_records(instrument_id);
CREATE INDEX IF NOT EXISTS idx_cal_records_date       ON calibration_records(cal_date);
CREATE INDEX IF NOT EXISTS idx_cal_records_result     ON calibration_records(overall_result);
CREATE INDEX IF NOT EXISTS idx_cal_records_tech       ON calibration_records(technician_id);
CREATE INDEX IF NOT EXISTS idx_audit_table_record     ON audit_log(table_name, record_id);
CREATE INDEX IF NOT EXISTS idx_audit_user             ON audit_log(changed_by);
CREATE INDEX IF NOT EXISTS idx_audit_time             ON audit_log(changed_at);
CREATE INDEX IF NOT EXISTS idx_sessions_token         ON sessions(token);
CREATE INDEX IF NOT EXISTS idx_sessions_user          ON sessions(user_id);
