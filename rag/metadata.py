from agent.settings import database_engine
import os
import json

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DATABASE_URL = os.environ["SOURCE_DATABASE_URL"]

engine = database_engine(DATABASE_URL) #The SQLAlchemy engine manages database connectivity and connection pooling.


def extract_metadata():

    inspector = inspect(engine) # The inspector provides methods for retrieving information about database objects.#Internally, SQLAlchemy queries PostgreSQL's system catalogs and metadata.

    schema = "retail"

    #Automatically discover tables
    tables = inspector.get_table_names(
        schema=schema
    )

    metadata = []

    for table in tables:
        # Extract column information
        columns = inspector.get_columns(
            table, schema=schema
        )

        # Extract primary key information
        primary_key = inspector.get_pk_constraint(
            table, schema=schema
        )

        # Extract foreign key information
        foreign_keys = inspector.get_foreign_keys(
            table, schema=schema
        )

        # Append the extracted metadata to the list    
        metadata.append({
            "table": f"{schema}.{table}",

            "columns": [
                {
                    "name": column["name"],
                    "type": str(column["type"])
                }
                for column in columns
            ],

            "primary_key": primary_key[
                "constrained_columns"
            ],

            "foreign_keys": foreign_keys
        })

    return metadata


if __name__ == "__main__":

    result = extract_metadata()

    print(json.dumps(result, indent=4, default=str))