def execute_purpose(connector, statement, params, result):
    with connector.connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(statement, params)
            if result == "one":
                return cursor.fetchone()
            if result == "all":
                return cursor.fetchall()
            if result == "none":
                return None
            raise ValueError("Unknown result mode")
