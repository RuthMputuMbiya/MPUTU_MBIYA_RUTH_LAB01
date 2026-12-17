"""LAB-01 - Test de connexion Python -> SQL Server (pyodbc + ODBC Driver 18).

Les paramètres de connexion sont lus dans le fichier .env.
Usage : python Scripts/test_sqlserver.py
"""
import os
import sys

import pyodbc
from dotenv import load_dotenv

load_dotenv()

host = os.getenv("SQL_SERVER_HOST")
port = os.getenv("SQL_SERVER_PORT", "1433")
database = os.getenv("SQL_SERVER_DATABASE")
user = os.getenv("SQL_SERVER_USERNAME")
password = os.getenv("SQL_SERVER_PASSWORD")
trust_cert = os.getenv("SQL_SERVER_TRUST_CERT", "no")

connection_string = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={host},{port};"
    f"DATABASE={database};"
    f"UID={user};"
    f"PWD={password};"
    "Encrypt=yes;"
    f"TrustServerCertificate={trust_cert};"
    "Connection Timeout=30;"
)

print(f"Connexion à {host},{port} / base {database} / login {user} ...")
try:
    with pyodbc.connect(connection_string) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT @@SERVERNAME, DB_NAME(), SUSER_SNAME(), @@VERSION"
        )
        server, db, login, version = cursor.fetchone()
        print("[SUCCESS] SQL Server connection successful")
        print(f"  Serveur : {server}")
        print(f"  Base    : {db}")
        print(f"  Login   : {login}")
        print(f"  Version : {version.splitlines()[0]}")
except pyodbc.Error as e:
    print("[FAILED] SQL Server connection failed:")
    print(e)
    sys.exit(1)
