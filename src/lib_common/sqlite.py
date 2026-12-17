import sqlite3
import pandas as pd
import logging

logger = logging.Logger(__name__)

DATE_FORMAT = '%Y-%m-%d'

def fetch(query: str, filename: str, count: int = 0):
    connect = sqlite3.connect(filename)
    cursor = connect.cursor()
    try:
        exec_obj = cursor.execute(query)
        if count == 1:
            res = exec_obj.fetchone()
        elif count > 1:
            res = exec_obj.fetchmany(count)
        else:
            res = exec_obj.fetchall()
    except Exception as ex:
        raise RuntimeError(f'Fetch failed: {ex}')
    connect.close()
    return res

def fetch_df(query: str, filename: str):
    connect = sqlite3.connect(filename)
    try:
        res = pd.read_sql_query(query, connect)
    except Exception as ex:
        raise RuntimeError(f'Fetch failed: {ex}') from ex
    connect.close()
    return res

def modify(query: str, filename: str) -> bool:
    connect = sqlite3.connect(filename)
    cursor = connect.cursor()
    try:
        logger.error(f'modifying {filename}: {query}')
        cursor.execute(query)
        connect.commit()
    except Exception as ex:
        raise RuntimeError(f'Modify failed: {ex}')
    connect.close()
    return True

