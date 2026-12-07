
import mysql.connector
from pymongo import MongoClient
from datetime import datetime, timezone

# =====================================
# 1. KONEKSI DATABASE
# =====================================

mysql_db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",  # Sesuaikan password MySQL kamu
    database="db_banjir_denpasar"
)

mongo_client = MongoClient("mongodb://localhost:27017/")
mongo_db = mongo_client["db_banjir_denpasar_nosql"]

collection_detail = mongo_db["report_details"]
collection_history = mongo_db["report_histories"]

cursor = mysql_db.cursor(dictionary=True)

# Menyimpan ID dokumen MongoDB yang dibuat
detail_id = None
history_id = None

try:
    # =====================================
    # 2. MENAMPILKAN DATA PENGGUNA
    # =====================================

    cursor.execute("SELECT user_id, name FROM users")
    users = cursor.fetchall()

    print("\n=== DAFTAR PENGGUNA ===")
    for user in users:
        print(user["user_id"], "-", user["name"])

    # =====================================
    # 3. MENAMPILKAN KATEGORI
    # =====================================

    cursor.execute(
        "SELECT category_id, category_name FROM categories"
    )
    categories = cursor.fetchall()

    print("\n=== DAFTAR KATEGORI ===")
    for category in categories:
        print(category["category_id"], "-", category["category_name"])

    # =====================================
    # 4. INPUT DATA LAPORAN
    # =====================================

    print("\n=== INPUT LAPORAN BANJIR ===")

    report_id = input("ID Laporan (contoh RPT-004): ")
    user_id = input("ID Pengguna: ")
    category_id = input("ID Kategori: ")

    title = input("Judul laporan: ")
    description = input("Deskripsi laporan: ")

    address = input("Alamat lokasi: ")
    water_level = input("Ketinggian air: ")
    photo = input("Nama file foto: ")

    longitude = float(input("Longitude: "))
    latitude = float(input("Latitude: "))

    # =====================================
    # 5. INSERT DATA KE MYSQL
    # =====================================

    sql = """
    INSERT INTO reports (
        report_id,
        user_id,
        category_id,
        title,
        description,
        status
    )
    VALUES (%s, %s, %s, %s, %s, %s)
    """

    cursor.execute(sql, (
        report_id,
        user_id,
        category_id,
        title,
        description,
        "Menunggu"
    ))

    # =====================================
    # 6. INSERT DETAIL KE MONGODB
    # =====================================

    detail = {
        "report_id": report_id,
        "location": {
            "type": "Point",
            "coordinates": [longitude, latitude]
        },
        "address": address,
        "water_level": water_level,
        "photos": [photo],
        "description_location": description
    }

    detail_result = collection_detail.insert_one(detail)
    detail_id = detail_result.inserted_id

    # =====================================
    # 7. INSERT RIWAYAT KE MONGODB
    # =====================================

    history = {
        "report_id": report_id,
        "status": "Menunggu",
        "note": "Laporan berhasil dikirim oleh masyarakat.",
        "updated_at": datetime.now(timezone.utc)
    }

    history_result = collection_history.insert_one(history)
    history_id = history_result.inserted_id

    # =====================================
    # 8. SIMPAN TRANSAKSI MYSQL
    # =====================================

    mysql_db.commit()

    print("\n================================")
    print("LAPORAN BERHASIL DITAMBAHKAN!")
    print("Data MySQL dan MongoDB tersimpan.")
    print("ID Laporan:", report_id)
    print("================================")

except Exception as e:

    # Batalkan transaksi MySQL jika terjadi kesalahan
    mysql_db.rollback()

    # Hapus dokumen MongoDB yang sempat dibuat
    if detail_id is not None:
        collection_detail.delete_one({"_id": detail_id})

    if history_id is not None:
        collection_history.delete_one({"_id": history_id})

    print("\nTerjadi kesalahan:", e)
    print("Proses penyimpanan dibatalkan.")

finally:
    cursor.close()
    mysql_db.close()
    mongo_client.close()
