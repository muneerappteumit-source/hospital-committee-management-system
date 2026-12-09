from sqlalchemy.orm import Session


def _execute_report(
    db: Session,
    procedure_name: str
) -> list[dict]:
    """
    Execute a read-only stored procedure and return its rows.
    """

    connection = db.connection()
    raw_connection = connection.connection.driver_connection
    cursor = raw_connection.cursor()

    try:
        cursor.execute(f"CALL {procedure_name}()")

        columns = [
            column[0]
            for column in cursor.description
        ]

        rows = [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

        # Consume any remaining result sets.
        while cursor.nextset():
            cursor.fetchall()

        return rows

    finally:
        cursor.close()


def get_member_summary(db: Session) -> list[dict]:
    return _execute_report(db, "sp_member_summary")


def get_members_by_designation(db: Session) -> list[dict]:
    return _execute_report(db, "sp_members_by_designation")


def get_members_by_district(db: Session) -> list[dict]:
    return _execute_report(db, "sp_members_by_district")


def get_member_gender_summary(db: Session) -> list[dict]:
    return _execute_report(db, "sp_member_gender_summary")


def get_member_details(db: Session) -> list[dict]:
    return _execute_report(db, "sp_member_details")
