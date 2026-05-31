import pymysql
class Datbase:
    def __init__(self):
        self.conn = pymysql.connect(host="localhost", user="root",password="",
                                    database="demo_shoes_22052026",
                                    charset="utf8mb4",
                                    cursorclass=pymysql.cursors.DictCursor)
    def select(self, sql, params=None):
        with self.conn.cursor() as cur:
            cur.execute(sql, params or())
            return cur.fetchall()
    def select_one(self, sql, params=None):
        with self.conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchone()
    def execute(self, sql, params=None):
        with self.conn.cursor() as cur:
            cur.execute(sql, params or ())
            self.conn.commit()