# Your SQL Generation Agent needs to know the actual MySQL database structure before generating SQL.
from sqlalchemy import inspect
from sqlalchemy.exc import SQLAlchemyError

from src.database.connection import engine

def get_database_schema():
    try:
        inspector = inspect(engine)
        schema = {}
        table_names = inspector.get_table_names()
        for table_name in table_names:
            column_details = []
            columns = inspector.get_columns(table_name)
            for column in columns:
                column_details.append({
                    "column_name": column["name"],
                    "data_type": str(column["type"]),
                    "nullable": column["nullable"],
                    "primary_key": column.get("primary_key", False)
                })
            primary_keys = inspector.get_pk_constraint(table_name)
            foreign_keys = inspector.get_foreign_keys(table_name)

            foreign_key_details = []

            for fk in foreign_keys:

                foreign_key_details.append({
                    "column": fk["constrained_columns"],
                    "references_table": fk["referred_table"],
                    "references_column": fk["referred_columns"]
                })

            schema[table_name] = {
                "columns": column_details,
                "primary_keys": primary_keys.get(
                    "constrained_columns", []
                ),
                "foreign_keys": foreign_key_details
            }
        return schema
    except SQLAlchemyError as e:
        raise RuntimeError(
            f"Failed to inspect database schema: {e}"
        ) from e


def schema_to_text(schema):

    schema_description = []

    for table_name, details in schema.items():

        schema_description.append(
            f"\nTable: {table_name}"
        )

        schema_description.append("Columns:")

        for column in details["columns"]:

            schema_description.append(
                f"- {column['column_name']} "
                f"({column['data_type']})"
            )

        schema_description.append(
            f"Primary Keys: {details['primary_keys']}"
        )

        schema_description.append("Foreign Keys:")

        for fk in details["foreign_keys"]:

            schema_description.append(
                f"- {fk['column']} references "
                f"{fk['references_table']}."
                f"{fk['references_column']}"
            )

    return "\n".join(schema_description)
