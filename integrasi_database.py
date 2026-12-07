
import mysql.connector
from pymongo import MongoClient
import json

# =====================================
# 1. KONEKSI KE DATABASE MYSQL
# =====================================

db_mysql = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",  # Isi jika MySQL menggunakan password
    database="db_banjir_denpasar"
)

cursor = db_mysql.cursor(dictionary=True)

# =====================================
# 2. KONEKSI KE DATABASE MONGODB
# =====================================

mongo_client = MongoClient("mongodb://localhost:27017/")

db_mongo = mongo_client["db_banjir_denpasar_nosql"]

collection_detail = db_mongo["report_details"]
collection_history = db_mongo["report_histories"]

# =====================================
# 3. MENGAMBIL DATA DARI MYSQL
# =====================================

query = """
SELECT
    r.report_id,
    r.title,
    r.description,
    r.status,
    r.created_at,
    u.name AS reporter,
    c.category_name
FROM reports r
JOIN users u ON r.user_id = u.user_id
JOIN categories c ON r.category_id = c.category_id
"""

cursor.execute(query)
data_laporan = cursor.fetchall()

# =====================================
# 4. MENGAMBIL DATA DARI MONGODB
# =====================================

report_ids = [data["report_id"] for data in data_laporan]

data_detail = list(
    collection_detail.find({
        "report_id": {"$in": report_ids}
    })
)

data_history = list(
    collection_history.find({
        "report_id": {"$in": report_ids}
    }).sort("updated_at", 1)
)

# Mengelompokkan detail berdasarkan report_id
detail_map = {
    item["report_id"]: item
    for item in data_detail
}

# Mengelompokkan riwayat berdasarkan report_id
history_map = {}

for item in data_history:
    report_id = item["report_id"]

    if report_id not in history_map:
        history_map[report_id] = []

    history_map[report_id].append(item)

# =====================================
# 5. MENGGABUNGKAN DATA MYSQL DAN MONGODB
# =====================================

hasil_integrasi = []

for laporan in data_laporan:
    report_id = laporan["report_id"]

    detail = detail_map.get(report_id, {})
    riwayat = history_map.get(report_id, [])

    laporan["detail_lokasi"] = detail
    laporan["riwayat_laporan"] = riwayat

    hasil_integrasi.append(laporan)

# =====================================
# 6. MENAMPILKAN HASIL INTEGRASI
# =====================================

print("\n===== HASIL INTEGRASI DATABASE =====")

print(
    json.dumps(
        hasil_integrasi,
        indent=4,
        default=str,
        ensure_ascii=False
    )
)

# =====================================
# 7. MENUTUP KONEKSI DATABASE
# =====================================

cursor.close()
db_mysql.close()
mongo_client.close()
