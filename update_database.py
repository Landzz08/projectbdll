
import mysql.connector
from pymongo import MongoClient

# Koneksi MySQL
mysql_db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="db_banjir_denpasar"
)

cursor = mysql_db.cursor()

# Koneksi MongoDB
mongo_client = MongoClient("mongodb://localhost:27017/")
mongo_db = mongo_client["db_banjir_denpasar_nosql"]

collection_detail = mongo_db["report_details"]

try:
    print("=== UPDATE LAPORAN BANJIR ===")

    report_id = input("Masukkan ID laporan: ")

    # Cek apakah laporan tersedia
    cursor.execute(
        "SELECT report_id FROM reports WHERE report_id = %s",
        (report_id,)
    )

    if cursor.fetchone() is None:
        print("Laporan tidak ditemukan!")
    else:
        judul = input("Judul laporan baru: ")
        deskripsi = input("Deskripsi baru: ")
        alamat = input("Alamat lokasi baru: ")
        ketinggian = input("Ketinggian air baru: ")

        # Update MySQL
        cursor.execute("""
            UPDATE reports
            SET title = %s, description = %s
            WHERE report_id = %s
        """, (judul, deskripsi, report_id))

        # Update MongoDB
        hasil = collection_detail.update_one(
            {"report_id": report_id},
            {"$set": {
                "address": alamat,
                "water_level": ketinggian
            }}
        )

        if hasil.matched_count == 0:
            mysql_db.rollback()
            print("Detail laporan tidak ditemukan di MongoDB.")
            print("Perubahan MySQL dibatalkan.")
        else:
            mysql_db.commit()
            print("\nLaporan berhasil diperbarui!")
            print("MySQL dan MongoDB sudah diperbarui.")

except Exception as e:
    mysql_db.rollback()
    print("Terjadi kesalahan:", e)

finally:
    cursor.close()
    mysql_db.close()
    mongo_client.close()
