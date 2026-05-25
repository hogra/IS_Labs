import http.server
import socketserver
import sqlite3
import json
import urllib.parse
import os
import re

PORT = 8000
DB_FILE = "erp_system.db"
SQL_SCHEMA_FILE = "database.sql"


class ERPServer(http.server.BaseHTTPRequestHandler):
    def get_db(self):
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        return conn

    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def _read_json(self):
        length = int(self.headers.get('Content-Length', 0))
        if length == 0: return {}
        return json.loads(self.rfile.read(length).decode('utf-8'))

    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        if path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            with open('index.html', 'rb') as f:
                self.wfile.write(f.read())

        elif path == '/script.js':
            self.send_response(200)
            self.send_header('Content-type', 'application/javascript')
            self.end_headers()
            with open('script.js', 'rb') as f:
                self.wfile.write(f.read())

        elif path == '/api/departments':
            with self.get_db() as conn:
                rows = conn.execute("SELECT * FROM departments").fetchall()
                self._send_json([dict(r) for r in rows])

        elif path == '/api/assets':
            with self.get_db() as conn:
                query = """
                    SELECT a.id, a.name, a.internal_code, a.department_id, d.name as dept_name 
                    FROM fixed_assets a 
                    LEFT JOIN departments d ON a.department_id = d.id
                    ORDER BY a.id DESC
                """
                rows = conn.execute(query).fetchall()
                self._send_json([dict(r) for r in rows])

        elif path == '/api/contractors':
            with self.get_db() as conn:
                rows = conn.execute("SELECT * FROM contractors ORDER BY id DESC").fetchall()
                self._send_json([dict(r) for r in rows])

        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        path = self.path
        body = self._read_json()

        with self.get_db() as conn:
            cursor = conn.cursor()

            if path == '/api/assets':
                cursor.execute("INSERT INTO fixed_assets (name, department_id, internal_code) VALUES (?, ?, ?)",
                               (body['name'], body['department_id'], body['internal_code']))

            elif path == '/api/assets/generate_code':
                cursor.execute("SELECT code FROM departments WHERE id = ?", (body['department_id'],))
                res = cursor.fetchone()
                d_code = res['code'] if res else "ERR"
                cursor.execute("SELECT COUNT(*) FROM fixed_assets WHERE department_id = ?", (body['department_id'],))
                count = cursor.fetchone()[0]
                self._send_json({"code": f"{d_code}-{count + 1}"})
                return

            elif path == '/api/assets/batch_update':
                cursor.execute(
                    "SELECT a.id, d.code, a.department_id FROM fixed_assets a JOIN departments d ON a.department_id = d.id WHERE a.internal_code = '' OR a.internal_code IS NULL")
                targets = cursor.fetchall()
                for t in targets:
                    cursor.execute("SELECT COUNT(*) FROM fixed_assets WHERE department_id = ? AND internal_code != ''",
                                   (t['department_id'],))
                    idx = cursor.fetchone()[0] + 1
                    cursor.execute("UPDATE fixed_assets SET internal_code = ? WHERE id = ?",
                                   (f"{t['code']}-{idx}", t['id']))
                self._send_json({"updated": len(targets)})
                conn.commit()
                return

            elif path == '/api/contractors':
                cursor.execute("INSERT INTO contractors (name, inn) VALUES (?, ?)", (body['name'], body['inn']))

            elif path == '/api/contractors/check_inn':
                cursor.execute("SELECT id, name, inn FROM contractors WHERE inn LIKE ? AND marked_for_deletion = 0",
                               (f"%{body['inn']}%",))
                self._send_json({"matches": [dict(r) for r in cursor.fetchall()]})
                return

            elif path == '/api/contractors/find_duplicates':
                cursor.execute(
                    "SELECT inn, COUNT(*) as cnt FROM contractors WHERE inn != '' AND marked_for_deletion = 0 GROUP BY inn HAVING cnt > 1")
                dups = cursor.fetchall()
                msgs = []
                for d in dups:
                    cursor.execute("SELECT id, name FROM contractors WHERE inn = ? ORDER BY id", (d['inn'],))
                    recs = cursor.fetchall()
                    for r in recs[1:]:
                        cursor.execute("UPDATE contractors SET marked_for_deletion = 1 WHERE id = ?", (r['id'],))
                        msgs.append(f"Помечен дубль: {r['name']}")
                conn.commit()
                self._send_json({"messages": msgs})
                return

            conn.commit()
            self._send_json({"status": "ok"})

    def do_PUT(self):
        path = self.path
        body = self._read_json()

        # Regex for ID extraction: /api/assets/5
        asset_match = re.match(r'/api/assets/(\d+)', path)
        contractor_match = re.match(r'/api/contractors/(\d+)', path)

        with self.get_db() as conn:
            cursor = conn.cursor()
            if asset_match:
                item_id = asset_match.group(1)
                cursor.execute("UPDATE fixed_assets SET name=?, department_id=?, internal_code=? WHERE id=?",
                               (body['name'], body['department_id'], body['internal_code'], item_id))
            elif contractor_match:
                item_id = contractor_match.group(1)
                cursor.execute("UPDATE contractors SET name=?, inn=? WHERE id=?",
                               (body['name'], body['inn'], item_id))

            conn.commit()
            self._send_json({"status": "updated"})

    def do_DELETE(self):
        path = self.path
        asset_match = re.match(r'/api/assets/(\d+)', path)
        contractor_match = re.match(r'/api/contractors/(\d+)', path)

        with self.get_db() as conn:
            cursor = conn.cursor()
            if asset_match:
                cursor.execute("DELETE FROM fixed_assets WHERE id=?", (asset_match.group(1),))
            elif contractor_match:
                cursor.execute("DELETE FROM contractors WHERE id=?", (contractor_match.group(1),))

            conn.commit()
            self._send_json({"status": "deleted"})


def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='contractors'")
    if not cursor.fetchone():
        with open(SQL_SCHEMA_FILE, 'r', encoding='utf-8') as f:
            cursor.executescript(f.read())
        conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), ERPServer) as httpd:
        print(f"Сервер запущен на http://localhost:{PORT}")
        httpd.serve_forever()