import pymysql
import sys

passwords = ["", "root", "password", "1234", "123456", "admin", "12345678"]
success = False
used_pwd = ""

for pwd in passwords:
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password=pwd,
            connect_timeout=3
        )
        cursor = connection.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS thermocity")
        print(f"SUCCESS:{pwd}")
        connection.close()
        success = True
        used_pwd = pwd
        break
    except Exception as e:
        pass

if not success:
    print("FAILED")
    sys.exit(1)
