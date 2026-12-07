
use("db_banjir_denpasar_nosql");

db.createCollection("report_details");
db.createCollection("report_histories");

db.report_details.createIndex({ location: "2dsphere" });

show("collections");
