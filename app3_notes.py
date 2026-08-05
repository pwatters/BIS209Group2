"""
Note-Taking Application - Vulnerable Web Application
BIS312 - Software Security and Quality Assurance

WARNING: This application contains deliberate security vulnerabilities
for educational purposes only. DO NOT deploy to production.

To run:
1. python setup_app3.py  (creates database)
2. python app3_notes.py
3. Open browser to http://localhost:8003
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import sqlite3
import json
import urllib.parse
from datetime import datetime

class NotesHandler(BaseHTTPRequestHandler):
    
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        query = urllib.parse.parse_qs(parsed_path.query)
        
        if path == '/':
            self.serve_file('app3_index.html')
        elif path == '/api/notes':
            self.get_notes(query)
        elif path == '/api/note':
            self.get_note(query)
        elif path == '/api/search':
            self.search_notes(query)
        elif path == '/api/export':
            self.export_notes(query)
        else:
            self.send_error(404)
    
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')
        
        try:
            data = json.loads(body)
        except:
            data = {}
        
        path = urllib.parse.urlparse(self.path).path
        
        if path == '/api/create':
            self.create_note(data)
        elif path == '/api/update':
            self.update_note(data)
        elif path == '/api/delete':
            self.delete_note(data)
        else:
            self.send_error(404)
    
    def create_note(self, data):
        """VULNERABILITY: No authentication, XSS in title/content"""
        title = data.get('title', '')
        content = data.get('content', '')
        category = data.get('category', 'General')
        
        # VULNERABILITY: No input sanitization - XSS possible
        # VULNERABILITY: No authentication - anyone can create notes
        
        conn = sqlite3.connect('app3_notes.db')
        cursor = conn.cursor()
        
        # VULNERABILITY: SQL injection possible
        query = f"INSERT INTO notes (title, content, category, created_at) VALUES ('{title}', '{content}', '{category}', '{datetime.now()}')"
        
        try:
            cursor.execute(query)
            conn.commit()
            note_id = cursor.lastrowid
            
            response = {
                'success': True,
                'message': 'Note created successfully',
                'id': note_id
            }
        except Exception as e:
            response = {
                'success': False,
                'message': f'Error creating note: {str(e)}'
            }
        
        conn.close()
        self.send_json(response)
    
    def get_notes(self, query):
        """VULNERABILITY: No access control"""
        category = query.get('category', [''])[0]
        
        conn = sqlite3.connect('app3_notes.db')
        cursor = conn.cursor()
        
        if category:
            # VULNERABILITY: SQL injection in category filter
            sql = f"SELECT id, title, content, category, created_at FROM notes WHERE category='{category}' ORDER BY created_at DESC"
        else:
            sql = "SELECT id, title, content, category, created_at FROM notes ORDER BY created_at DESC"
        
        try:
            cursor.execute(sql)
            notes = cursor.fetchall()
            
            note_list = []
            for note in notes:
                note_list.append({
                    'id': note[0],
                    'title': note[1],
                    'content': note[2],
                    'category': note[3],
                    'created_at': note[4]
                })
            
            response = {'success': True, 'notes': note_list}
        except Exception as e:
            response = {'success': False, 'message': str(e)}
        
        conn.close()
        self.send_json(response)
    
    def get_note(self, query):
        """VULNERABILITY: IDOR - no ownership validation"""
        note_id = query.get('id', [''])[0]
        
        conn = sqlite3.connect('app3_notes.db')
        cursor = conn.cursor()
        
        # VULNERABILITY: SQL injection
        # VULNERABILITY: No access control check
        sql = f"SELECT id, title, content, category, created_at FROM notes WHERE id={note_id}"
        
        try:
            cursor.execute(sql)
            note = cursor.fetchone()
            
            if note:
                response = {
                    'success': True,
                    'note': {
                        'id': note[0],
                        'title': note[1],
                        'content': note[2],
                        'category': note[3],
                        'created_at': note[4]
                    }
                }
            else:
                response = {'success': False, 'message': 'Note not found'}
        except Exception as e:
            response = {'success': False, 'message': str(e)}
        
        conn.close()
        self.send_json(response)
    
    def update_note(self, data):
        """VULNERABILITY: IDOR, XSS, SQL injection"""
        note_id = data.get('id', '')
        title = data.get('title', '')
        content = data.get('content', '')
        category = data.get('category', '')
        
        # VULNERABILITY: No authentication or authorization
        # VULNERABILITY: XSS in updated content
        # VULNERABILITY: SQL injection
        
        conn = sqlite3.connect('app3_notes.db')
        cursor = conn.cursor()
        
        query = f"UPDATE notes SET title='{title}', content='{content}', category='{category}' WHERE id={note_id}"
        
        try:
            cursor.execute(query)
            conn.commit()
            response = {'success': True, 'message': 'Note updated successfully'}
        except Exception as e:
            response = {'success': False, 'message': str(e)}
        
        conn.close()
        self.send_json(response)
    
    def delete_note(self, data):
        """VULNERABILITY: No authorization check"""
        note_id = data.get('id', '')
        
        # VULNERABILITY: Anyone can delete any note
        
        conn = sqlite3.connect('app3_notes.db')
        cursor = conn.cursor()
        
        # VULNERABILITY: SQL injection
        query = f"DELETE FROM notes WHERE id={note_id}"
        
        try:
            cursor.execute(query)
            conn.commit()
            response = {'success': True, 'message': 'Note deleted successfully'}
        except Exception as e:
            response = {'success': False, 'message': str(e)}
        
        conn.close()
        self.send_json(response)
    
    def search_notes(self, query):
        """VULNERABILITY: SQL injection in search"""
        search_term = query.get('q', [''])[0]
        
        conn = sqlite3.connect('app3_notes.db')
        cursor = conn.cursor()
        
        # VULNERABILITY: SQL injection - unparameterized search
        sql = f"SELECT id, title, content, category, created_at FROM notes WHERE title LIKE '%{search_term}%' OR content LIKE '%{search_term}%'"
        
        try:
            cursor.execute(sql)
            notes = cursor.fetchall()
            
            note_list = []
            for note in notes:
                note_list.append({
                    'id': note[0],
                    'title': note[1],
                    'content': note[2][:100] + '...' if len(note[2]) > 100 else note[2],
                    'category': note[3],
                    'created_at': note[4]
                })
            
            response = {'success': True, 'notes': note_list}
        except Exception as e:
            # VULNERABILITY: Error messages leak database structure
            response = {'success': False, 'message': f'Search error: {str(e)}'}
        
        conn.close()
        self.send_json(response)
    
    def export_notes(self, query):
        """VULNERABILITY: No access control on export"""
        format_type = query.get('format', ['json'])[0]
        
        conn = sqlite3.connect('app3_notes.db')
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, title, content, category, created_at FROM notes")
        notes = cursor.fetchall()
        conn.close()
        
        if format_type == 'json':
            note_list = []
            for note in notes:
                note_list.append({
                    'id': note[0],
                    'title': note[1],
                    'content': note[2],
                    'category': note[3],
                    'created_at': note[4]
                })
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Disposition', 'attachment; filename="notes_export.json"')
            self.end_headers()
            self.wfile.write(json.dumps(note_list, indent=2).encode('utf-8'))
        else:
            # Export as text
            text_content = "NOTES EXPORT\n" + "=" * 50 + "\n\n"
            for note in notes:
                text_content += f"Title: {note[1]}\n"
                text_content += f"Category: {note[3]}\n"
                text_content += f"Created: {note[4]}\n"
                text_content += f"Content:\n{note[2]}\n"
                text_content += "-" * 50 + "\n\n"
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/plain')
            self.send_header('Content-Disposition', 'attachment; filename="notes_export.txt"')
            self.end_headers()
            self.wfile.write(text_content.encode('utf-8'))
    
    def serve_file(self, filename):
        """Serve HTML files"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
            
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            # VULNERABILITY: No CSP or other security headers
            self.end_headers()
            self.wfile.write(content.encode('utf-8'))
        except FileNotFoundError:
            self.send_error(404)
    
    def send_json(self, data):
        """Send JSON response"""
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        # VULNERABILITY: Permissive CORS
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))
    
    def log_message(self, format, *args):
        """Override to customize logging"""
        print(f"[{self.date_time_string()}] {format % args}")

if __name__ == '__main__':
    server_address = ('', 8003)
    httpd = HTTPServer(server_address, NotesHandler)
    print('=' * 60)
    print('Note-Taking Application - VULNERABLE APPLICATION')
    print('=' * 60)
    print('Server running on http://localhost:8003')
    print('Press Ctrl+C to stop')
    print('=' * 60)
    httpd.serve_forever()
