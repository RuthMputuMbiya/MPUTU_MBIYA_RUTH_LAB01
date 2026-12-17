"""LAB-01 - Test de disponibilité de MinIO et des buckets Bronze / Silver / Gold.

Les accès sont lus dans le fichier .env (jamais écrits dans le code).
Usage : python Scripts/test_minio.py
"""
import os
import sys

import boto3
from botocore.client import Config
from dotenv import load_dotenv

load_dotenv()

REQUIRED_BUCKETS = ["upl-bronze", "upl-silver", "upl-gold"]

s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("MINIO_ENDPOINT", "http://localhost:9000"),
    aws_access_key_id=os.getenv("MINIO_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("MINIO_SECRET_KEY"),
    config=Config(signature_version="s3v4"),
    region_name="us-east-1",
)

try:
    existing = [b["Name"] for b in s3.list_buckets()["Buckets"]]
except Exception as e:  # MinIO arrêté, mauvais endpoint ou mauvais identifiants
    print("[FAILED] MinIO inaccessible :", e)
    sys.exit(1)

print("[SUCCESS] MinIO accessible -", os.getenv("MINIO_ENDPOINT"))
missing = []
for name in REQUIRED_BUCKETS:
    status = "OK" if name in existing else "MANQUANT"
    if name not in existing:
        missing.append(name)
    print(f"  - {name:<12} {status}")

sys.exit(1 if missing else 0)
