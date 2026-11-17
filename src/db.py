"""Shared database connection. Everyone imports get_engine() from here."""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()  # reads the git-ignored .env file


def get_engine():
    url = "postgresql+psycopg2://{user}:{password}@{host}:{port}/{name}".format(
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        host=os.environ.get("DB_HOST", "localhost"),
        port=os.environ.get("DB_PORT", "5432"),
        name=os.environ["DB_NAME"],
    )
    return create_engine(url)
