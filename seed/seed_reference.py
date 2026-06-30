"""
Seed script: roles, instrument types, classification types, cal strategies,
cal procedure templates, and the default admin user.
Run via seed_runner.run() or directly: python seed_reference.py
"""
import os
import sys
import sqlite3

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
from config import DATABASE_PATH
from werkzeug.security import generate_password_hash


def run():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    # ── Roles ────────────────────────────────────────────────
    roles = [
        ('admin',       'Administrator',           1, 1, 1, 1, 1, 1, 1),
        ('engineering', 'Engineering',             1, 0, 0, 1, 0, 0, 0),
        ('quality',     'Quality',                 0, 1, 0, 1, 0, 1, 0),
        ('technician',  'Calibration Technician',  0, 0, 1, 0, 0, 0, 0),
        ('asset_owner', 'Asset Owner',             0, 0, 0, 0, 0, 0, 0),
        ('read_only',   'Read Only',               0, 0, 0, 0, 0, 0, 0),
    ]
    conn.executemany(
        """INSERT OR IGNORE INTO roles
           (name, display_name, can_add_assets, can_approve_assets, can_perform_cal,
            can_approve_cal, can_manage_users, can_view_audit, can_edit_config)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        roles
    )

    # ── Classification types ─────────────────────────────────
    classifications = [
        ('Product Critical', 1, '#ef4444', 'Directly impacts product quality'),
        ('Safety / EHS',     2, '#f59e0b', 'Safety, environmental, health impact'),
        ('Process Support',  3, '#3b82f6', 'Supports process but not directly critical'),
        ('Non-Critical',     4, '#94a3b8', 'Monitoring only, no direct GMP impact'),
    ]
    conn.executemany(
        "INSERT OR IGNORE INTO classification_types (name, priority, color_hex, description) VALUES (?,?,?,?)",
        classifications
    )

    # ── Calibration strategies ───────────────────────────────
    strategies = [
        ('TBC', 'Time Based Calibration',    'Fixed calendar interval',              1),
        ('TOU', 'Time of Use Calibration',   'Interval based on usage hours',        1),
        ('FC',  'Function Check',            'Periodic functional verification',     1),
        ('CBC', 'Condition Based Calibration','Triggered by condition/event',        0),
        ('NCR', 'No Calibration Required',   'Instrument does not require cal',      0),
        ('COD', 'Calibration on Demand',     'Calibrated only when needed',          0),
    ]
    conn.executemany(
        "INSERT OR IGNORE INTO cal_strategies (code, name, description, requires_interval) VALUES (?,?,?,?)",
        strategies
    )

    # ── Instrument types ─────────────────────────────────────
    instrument_types = [
        ('Temperature',           '°C',    0.5,  '°C',    '🌡️',  1),
        ('Pressure',              'PSI',   0.25, '%FS',   '📊',  2),
        ('Flow — Coriolis',       'kg/hr', 0.1,  '%RD',   '💧',  3),
        ('Flow — Ultrasonic',     'm³/hr', 0.5,  '%RD',   '🌊',  4),
        ('Flow — Turbine',        'L/min', 1.0,  '%RD',   '⚙️',  5),
        ('Flow — Magnetic',       'L/min', 0.5,  '%RD',   '🧲',  6),
        ('pH',                    'pH',    0.1,  'pH',    '⚗️',  7),
        ('Turbidity',             'NTU',   0.1,  'NTU',   '🔬',  8),
        ('Conductivity',          'µS/cm', 0.5,  'µS/cm', '⚡',  9),
        ('Gas Thermal Flow',      'SLPM',  2.0,  '%RD',   '💨', 10),
        ('Humidity',              '%RH',   2.0,  '%RH',   '💦', 11),
        ('Differential Pressure', 'inWC',  0.5,  '%FS',   '△',  12),
        ('Air Flow Rate',         'CFM',   5.0,  '%FS',   '🌬️', 13),
        ('Valve',                 None,    None,  None,   '🔧', 14),
        ('Control Valve',         '% open',1.0,  '%FS',   '🎛️', 15),
    ]
    conn.executemany(
        """INSERT OR IGNORE INTO instrument_types
           (name, default_units, default_tolerance, default_tol_unit, icon_emoji, sort_order)
           VALUES (?,?,?,?,?,?)""",
        instrument_types
    )

    # ── Cal procedure templates (5 points per type) ──────────
    valve_types = {'Valve', 'Control Valve'}
    std_points = [
        (1, '0% Span',    0.0),
        (2, '25% Span',  25.0),
        (3, '50% Span',  50.0),
        (4, '75% Span',  75.0),
        (5, '100% Span',100.0),
    ]
    valve_points = [
        (1, 'Closed (0%)',      0.0),
        (2, '25% Open',        25.0),
        (3, '50% Open',        50.0),
        (4, '75% Open',        75.0),
        (5, 'Full Open (100%)',100.0),
    ]

    for (name, units, tol, tol_unit, icon, sort) in instrument_types:
        row = conn.execute(
            "SELECT id FROM instrument_types WHERE name = ?", (name,)
        ).fetchone()
        if not row:
            continue
        type_id = row[0]
        points = valve_points if name in valve_types else std_points
        for (order, label, pct) in points:
            conn.execute(
                """INSERT OR IGNORE INTO cal_procedure_templates
                   (instrument_type_id, point_order, point_label, span_percent)
                   VALUES (?,?,?,?)""",
                (type_id, order, label, pct)
            )

    # ── Default admin user ───────────────────────────────────
    existing = conn.execute(
        "SELECT id FROM users WHERE username = 'admin'"
    ).fetchone()
    if not existing:
        admin_role = conn.execute(
            "SELECT id FROM roles WHERE name = 'admin'"
        ).fetchone()
        pw_hash = generate_password_hash('CalTrack2025!')
        conn.execute(
            """INSERT INTO users (username, email, full_name, role_id, password_hash, must_change_pw)
               VALUES ('admin', 'admin@pear.local', 'System Administrator', ?, ?, 1)""",
            (admin_role[0], pw_hash)
        )

    conn.commit()
    conn.close()
    print("seed_reference: done")


if __name__ == '__main__':
    run()
