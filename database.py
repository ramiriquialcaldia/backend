# import pyodbc

# # Conexión directa por IP y puerto estándar
# DB_SERVER = "127.0.0.1,1433"
# DB_NAME = "AlcaldiaRamiriquiDB"
# DB_USER = "sa"
# DB_PASSWORD = "jhNLRKEYj_oFpPSAIdE"

# CONNECTION_STRING = (
#     "DRIVER={ODBC Driver 17 for SQL Server};"
#     f"SERVER={DB_SERVER};"
#     f"DATABASE={DB_NAME};"
#     f"UID={DB_USER};"
#     f"PWD={DB_PASSWORD};"
#     "TrustServerCertificate=yes;"
# )

# def get_connection():
#     try:
#         # timeout=5 evita que se quede colgado si hay problema de red
#         conn = pyodbc.connect(CONNECTION_STRING, timeout=5)
#         return conn
#     except Exception as e:
#         print(f"Error al conectar con SQL Server: {e}")
#         raise e



# AZURE
import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()

DB_SERVER = os.environ["DB_SERVER"]
DB_PORT = os.getenv("DB_PORT", "1433")
DB_NAME = os.environ["DB_NAME"]
DB_USER = os.environ["DB_USER"]
DB_PASSWORD = os.environ["DB_PASSWORD"]

DB_DRIVER = os.getenv(
    "DB_DRIVER",
    "ODBC Driver 17 for SQL Server"
)

def odbc_value(value):
    return "{" + value.replace("}", "}}") + "}"

CONNECTION_STRING = (
    f"DRIVER={odbc_value(DB_DRIVER)};"
    f"SERVER=tcp:{DB_SERVER},{DB_PORT};"
    f"DATABASE={odbc_value(DB_NAME)};"
    f"UID={odbc_value(DB_USER)};"
    f"PWD={odbc_value(DB_PASSWORD)};"
    "Encrypt=yes;"
    "TrustServerCertificate=no;"
    # "Connection Timeout=120;"
)

def get_connection():
    try:
        return pyodbc.connect(
            CONNECTION_STRING,
            timeout=120
        )
    except pyodbc.Error:
        print("Error al conectar con Azure SQL.")
        raise
