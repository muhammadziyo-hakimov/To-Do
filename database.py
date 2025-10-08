from psycopg2 import connect
from environs import Env

env = Env()
env.read_env()


def get_connect():
    return connect(
        database = env.str("DB"),
        password = env.str("PWD"),
        user = env.str("USER"),
        host = env.str("HOST"),
        port = env.str("PORT"),
    )


def query_get(sql, params=None):
    try:
        with get_connect() as db:
            db.autocommit = True
            with db.cursor() as dbc:
                dbc.execute(sql, params)

                data = dbc.fetchall()

                return data
    except:
        return None
    
def query_get_one(sql, params=None):
    try:
        with get_connect() as db:
            db.autocommit = True
            with db.cursor() as dbc:
                dbc.execute(sql, params)

                data = dbc.fetchone()

                return data
    except:
        return None
   
    
def query(sql, params=None):
    with get_connect() as db:
        db.autocommit = True
        with db.cursor() as dbc:
            dbc.execute(sql, params)
    
    

