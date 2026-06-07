import mysql.connector

def get_connection():

    conn = mysql.connector.connect(
        host="mysql-105a858-shreecoder782386-5c2e.c.aivencloud.com",
        port=16807,
        user="Gaurav",
        password="AVNS_x7rCYj00owrRr7bgPNI",
        database="company_collection_db1"
    )

    return conn