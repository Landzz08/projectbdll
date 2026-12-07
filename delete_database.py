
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
collection_history = mongo_db["report_histories"]

try:
    print("=== HAPUS LAPORAN BANJIR ===")

    report_id = input("Masukkan ID laporan yang ingin dihapus: ")

    # Periksa laporan di MySQL
    cursor.execute(
        "SELECT report_id FROM reports WHERE report_id = %s",
        (report_id,)
    )

    if cursor.fetchone() is None:
        print("Laporan tidak ditemukan!")
    else:
        konfirmasi = input(
            f"Yakin ingin menghapus {report_id}? (y/n): "
        )

        if konfirmasi.lower() == "y":

            # Hapus detail dari MongoDB
            collection_detail.delete_many({
                "report_id": report_id
            })

            # Hapus riwayat dari MongoDB
            collection_history.delete_many({
                "report_id": report_id
            })

            # Hapus laporan dari MySQL
            cursor.execute(
                "DELETE FROM reports WHERE report_id = %s",
                (report_id,)
            )

            mysql_db.commit()

            print("\nLaporan berhasil dihapus!")
            print("Data MySQL dan MongoDB telah dihapus.")

        else:
            print("Penghapusan dibatalkan.")

except Exception as e:
    mysql_db.rollback()
    print("Terjadi kesalahan:", e)

finally:
    cursor.close()
    mysql_db.close()
    mongo_client.close()
