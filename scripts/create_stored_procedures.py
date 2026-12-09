
from sqlalchemy import text

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from db import engine


PROCEDURES = {
    "sp_member_summary": """
        CREATE PROCEDURE sp_member_summary()
        SQL SECURITY INVOKER
        READS SQL DATA
        BEGIN
            SELECT
                COUNT(*) AS total_members,
                COALESCE(SUM(is_active = 1), 0) AS active_members,
                COALESCE(SUM(is_active = 0), 0) AS inactive_members,
                COALESCE(SUM(is_admin = 1), 0) AS administrators,
                COALESCE(SUM(is_admin = 0), 0) AS regular_members
            FROM members;
        END
    """,

    "sp_members_by_designation": """
        CREATE PROCEDURE sp_members_by_designation()
        SQL SECURITY INVOKER
        READS SQL DATA
        BEGIN
            SELECT
                d.id AS designation_id,
                d.name AS designation,
                COUNT(m.mid) AS total_members,
                COALESCE(SUM(m.is_active = 1), 0) AS active_members,
                COALESCE(SUM(m.is_active = 0), 0) AS inactive_members
            FROM designations AS d
            LEFT JOIN members AS m
                ON m.ddid = d.id
            GROUP BY d.id, d.name
            ORDER BY d.name;
        END
    """,

    "sp_members_by_district": """
        CREATE PROCEDURE sp_members_by_district()
        SQL SECURITY INVOKER
        READS SQL DATA
        BEGIN
            SELECT
                d.id AS district_id,
                d.name AS district,
                c.name AS country,
                COUNT(m.mid) AS total_members,
                COALESCE(SUM(m.is_active = 1), 0) AS active_members,
                COALESCE(SUM(m.is_active = 0), 0) AS inactive_members
            FROM districts AS d
            LEFT JOIN countries AS c
                ON c.id = d.country_id
            LEFT JOIN members AS m
                ON m.did = d.id
            GROUP BY d.id, d.name, c.name
            ORDER BY c.name, d.name;
        END
    """,

    "sp_member_gender_summary": """
        CREATE PROCEDURE sp_member_gender_summary()
        SQL SECURITY INVOKER
        READS SQL DATA
        BEGIN
            SELECT
                COALESCE(
                    NULLIF(TRIM(gender), ''),
                    'Not specified'
                ) AS gender,
                COUNT(*) AS total_members
            FROM members
            GROUP BY
                COALESCE(
                    NULLIF(TRIM(gender), ''),
                    'Not specified'
                )
            ORDER BY gender;
        END
    """,

    "sp_member_details": """
        CREATE PROCEDURE sp_member_details()
        SQL SECURITY INVOKER
        READS SQL DATA
        BEGIN
            SELECT
                m.mid AS member_id,
                m.code AS member_code,
                m.name AS member_name,
                m.email,
                m.doj AS joining_date,
                m.gender,
                des.name AS designation,
                dis.name AS district,
                c.name AS country,
                m.is_active,
                m.is_admin,
                m.created_at
            FROM members AS m
            LEFT JOIN designations AS des
                ON des.id = m.ddid
            LEFT JOIN districts AS dis
                ON dis.id = m.did
            LEFT JOIN countries AS c
                ON c.id = m.cid
            ORDER BY m.mid;
        END
    """,
}


def create_stored_procedures():
    expected_database = "committee_management"
    created_procedures = []

    with engine.connect() as connection:
        database_name = connection.execute(
            text("SELECT DATABASE()")
        ).scalar_one()

        if database_name != expected_database:
            raise RuntimeError(
                f"Wrong database selected: {database_name}"
            )

        print(f"Connected database: {database_name}")

        existing = connection.execute(
            text("""
                SELECT ROUTINE_NAME
                FROM information_schema.ROUTINES
                WHERE ROUTINE_SCHEMA = DATABASE()
                  AND ROUTINE_TYPE = 'PROCEDURE'
            """)
        ).scalars().all()

        existing = [
            name for name in existing
            if name in PROCEDURES
        ]

        if existing:
            raise RuntimeError(
                "These procedures already exist. "
                "Nothing was created: "
                + ", ".join(existing)
            )

        print("Pre-check passed. No conflicting procedures found.")

        for procedure_name, statement in PROCEDURES.items():
            connection.exec_driver_sql(statement)
            connection.commit()

            created_procedures.append(procedure_name)
            print(f"Created: {procedure_name}")

        print("\nAll five stored procedures were created successfully.")


if __name__ == "__main__":
    create_stored_procedures()

