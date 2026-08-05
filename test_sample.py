"""
Sample Automated Test Scripts
BIS312 - Software Security and Quality Assurance
Assessment 3 Example

This file demonstrates how students should write automated tests
for the vulnerable applications using pytest and requests.

To run:
    pip install pytest requests
    pytest test_sample.py -v
"""

import pytest
import requests
import json

# Base URLs for the three applications
BASE_URL_APP1 = 'http://localhost:8001'
BASE_URL_APP2 = 'http://localhost:8002'
BASE_URL_APP3 = 'http://localhost:8003'


# ========================================
# APP 1: User Management System Tests
# ========================================

class TestApp1UserManagement:
    """Test suite for User Management System"""
    
    def test_homepage_loads(self):
        """Test that the homepage loads successfully"""
        response = requests.get(f'{BASE_URL_APP1}/')
        assert response.status_code == 200
        assert 'User Management' in response.text
    
    def test_valid_login(self):
        """Test login with valid credentials"""
        payload = {
            'username': 'admin',
            'password': 'admin123'
        }
        response = requests.post(f'{BASE_URL_APP1}/api/login', json=payload)
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert 'user' in data
        assert data['user']['username'] == 'admin'
    
    def test_invalid_login(self):
        """Test login with invalid credentials"""
        payload = {
            'username': 'admin',
            'password': 'wrongpassword'
        }
        response = requests.post(f'{BASE_URL_APP1}/api/login', json=payload)
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == False
        assert 'Invalid credentials' in data['message']
    
    def test_sql_injection_vulnerability_login(self):
        """Test that SQL injection vulnerability exists in login (for Assessment 1)"""
        # This test PASSES if the vulnerability exists (demonstrating it)
        payload = {
            'username': "admin' OR '1'='1'--",
            'password': 'anything'
        }
        response = requests.post(f'{BASE_URL_APP1}/api/login', json=payload)
        data = response.json()
        
        # If vulnerable, this should succeed
        assert data['success'] == True, "SQL injection vulnerability should exist"
    
    def test_user_registration(self):
        """Test user registration functionality"""
        payload = {
            'username': f'testuser_{pytest.timestamp}',  # Use unique username
            'email': f'test_{pytest.timestamp}@example.com',
            'password': 'testpass123'
        }
        response = requests.post(f'{BASE_URL_APP1}/api/register', json=payload)
        data = response.json()
        
        assert response.status_code == 200
        # Either success or "already exists" is acceptable
        assert data['success'] == True or 'already exists' in data.get('message', '')
    
    def test_get_users_list(self):
        """Test retrieving users list"""
        response = requests.get(f'{BASE_URL_APP1}/api/users')
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert 'users' in data
        assert len(data['users']) > 0
    
    def test_user_search(self):
        """Test user search functionality"""
        response = requests.get(f'{BASE_URL_APP1}/api/users?search=admin')
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert len(data['users']) >= 1
        # Verify admin user is in results
        usernames = [u['username'] for u in data['users']]
        assert 'admin' in usernames
    
    def test_get_user_profile(self):
        """Test retrieving a specific user profile"""
        response = requests.get(f'{BASE_URL_APP1}/api/user?id=1')
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert 'user' in data
        assert data['user']['id'] == 1
    
    def test_idor_vulnerability(self):
        """Test IDOR vulnerability - can access any user's profile"""
        # Access user ID 2 without authentication
        response = requests.get(f'{BASE_URL_APP1}/api/user?id=2')
        data = response.json()
        
        # Should succeed (demonstrating IDOR vulnerability)
        assert data['success'] == True
        assert data['user']['id'] == 2


# ========================================
# APP 2: File Upload/Download Service Tests
# ========================================

class TestApp2FileService:
    """Test suite for File Upload/Download Service"""
    
    def test_homepage_loads(self):
        """Test that the file service homepage loads"""
        response = requests.get(f'{BASE_URL_APP2}/')
        assert response.status_code == 200
        assert 'File Upload' in response.text
    
    def test_list_files(self):
        """Test listing uploaded files"""
        response = requests.get(f'{BASE_URL_APP2}/api/files')
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert 'files' in data
    
    def test_file_upload(self):
        """Test file upload functionality"""
        # Create a test file
        files = {
            'file': ('test.txt', b'This is test content', 'text/plain')
        }
        response = requests.post(f'{BASE_URL_APP2}/api/upload', files=files)
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert 'test.txt' in data['filename']
    
    def test_file_download(self):
        """Test file download functionality"""
        # First upload a file
        files = {'file': ('download_test.txt', b'Download me!', 'text/plain')}
        upload_response = requests.post(f'{BASE_URL_APP2}/api/upload', files=files)
        
        # Then download it
        download_response = requests.get(f'{BASE_URL_APP2}/api/download?file=download_test.txt')
        
        assert download_response.status_code == 200
        assert b'Download me!' in download_response.content
    
    def test_path_traversal_vulnerability(self):
        """Test path traversal vulnerability exists"""
        # Attempt to read the application source code
        response = requests.get(f'{BASE_URL_APP2}/api/download?file=../app2_file_service.py')
        
        # If vulnerable, should return file content
        # This test documents the vulnerability
        if response.status_code == 200:
            assert b'def' in response.content or b'import' in response.content
    
    def test_file_deletion(self):
        """Test file deletion functionality"""
        # Upload a file first
        files = {'file': ('delete_me.txt', b'Delete this', 'text/plain')}
        requests.post(f'{BASE_URL_APP2}/api/upload', files=files)
        
        # Delete it
        payload = {'filename': 'delete_me.txt'}
        response = requests.post(
            f'{BASE_URL_APP2}/api/delete',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload)
        )
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True


# ========================================
# APP 3: Note-Taking Application Tests
# ========================================

class TestApp3Notes:
    """Test suite for Note-Taking Application"""
    
    def test_homepage_loads(self):
        """Test that notes app homepage loads"""
        response = requests.get(f'{BASE_URL_APP3}/')
        assert response.status_code == 200
        assert 'Note' in response.text
    
    def test_create_note(self):
        """Test creating a new note"""
        payload = {
            'title': 'Test Note',
            'content': 'This is a test note',
            'category': 'General'
        }
        response = requests.post(
            f'{BASE_URL_APP3}/api/create',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload)
        )
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert 'id' in data
    
    def test_get_all_notes(self):
        """Test retrieving all notes"""
        response = requests.get(f'{BASE_URL_APP3}/api/notes')
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert 'notes' in data
        assert len(data['notes']) > 0
    
    def test_get_note_by_id(self):
        """Test retrieving a specific note"""
        # First create a note
        create_payload = {
            'title': 'Specific Note',
            'content': 'Content for retrieval test',
            'category': 'Work'
        }
        create_response = requests.post(
            f'{BASE_URL_APP3}/api/create',
            json=create_payload
        )
        note_id = create_response.json()['id']
        
        # Retrieve it
        response = requests.get(f'{BASE_URL_APP3}/api/note?id={note_id}')
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert data['note']['title'] == 'Specific Note'
    
    def test_search_notes(self):
        """Test note search functionality"""
        response = requests.get(f'{BASE_URL_APP3}/api/search?q=test')
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert 'notes' in data
    
    def test_sql_injection_in_search(self):
        """Test SQL injection vulnerability in search"""
        # This should return all notes if vulnerable
        response = requests.get(f"{BASE_URL_APP3}/api/search?q=' OR '1'='1")
        data = response.json()
        
        # If vulnerable, returns results (documenting the vulnerability)
        assert data['success'] == True
        if len(data['notes']) > 0:
            print("SQL injection vulnerability confirmed in search")
    
    def test_filter_by_category(self):
        """Test filtering notes by category"""
        response = requests.get(f'{BASE_URL_APP3}/api/notes?category=General')
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True
        # All returned notes should be General category
        for note in data['notes']:
            assert note['category'] == 'General'
    
    def test_update_note(self):
        """Test updating a note"""
        # Create a note first
        create_payload = {
            'title': 'Original Title',
            'content': 'Original content',
            'category': 'Personal'
        }
        create_response = requests.post(f'{BASE_URL_APP3}/api/create', json=create_payload)
        note_id = create_response.json()['id']
        
        # Update it
        update_payload = {
            'id': note_id,
            'title': 'Updated Title',
            'content': 'Updated content',
            'category': 'Work'
        }
        response = requests.post(f'{BASE_URL_APP3}/api/update', json=update_payload)
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True
    
    def test_delete_note(self):
        """Test deleting a note"""
        # Create a note
        create_payload = {
            'title': 'To Delete',
            'content': 'This will be deleted',
            'category': 'General'
        }
        create_response = requests.post(f'{BASE_URL_APP3}/api/create', json=create_payload)
        note_id = create_response.json()['id']
        
        # Delete it
        delete_payload = {'id': note_id}
        response = requests.post(f'{BASE_URL_APP3}/api/delete', json=delete_payload)
        data = response.json()
        
        assert response.status_code == 200
        assert data['success'] == True
    
    def test_export_notes_json(self):
        """Test exporting notes as JSON"""
        response = requests.get(f'{BASE_URL_APP3}/api/export?format=json')
        
        assert response.status_code == 200
        assert response.headers['Content-Type'] == 'application/json'
        
        # Should be valid JSON
        data = response.json()
        assert isinstance(data, list)
    
    def test_export_notes_text(self):
        """Test exporting notes as text"""
        response = requests.get(f'{BASE_URL_APP3}/api/export?format=txt')
        
        assert response.status_code == 200
        assert response.headers['Content-Type'] == 'text/plain'
        assert b'NOTES EXPORT' in response.content


# ========================================
# Pytest Configuration and Fixtures
# ========================================

@pytest.fixture(scope='session', autouse=True)
def setup_timestamp():
    """Create a unique timestamp for this test session"""
    import time
    pytest.timestamp = int(time.time())


def pytest_configure(config):
    """Configure pytest with custom markers"""
    config.addinivalue_line(
        "markers", "security: mark test as a security vulnerability test"
    )
    config.addinivalue_line(
        "markers", "functional: mark test as a functional test"
    )


# ========================================
# Example Test Report Generator
# ========================================

def generate_test_report():
    """
    Example function showing how to generate a test report
    Students can extend this for Assessment 3
    """
    import subprocess
    
    # Run pytest with coverage and generate HTML report
    result = subprocess.run([
        'pytest',
        '--verbose',
        '--html=test_report.html',
        '--self-contained-html',
        '--cov=.',
        '--cov-report=html'
    ])
    
    return result.returncode


if __name__ == '__main__':
    """
    Students can run this file directly or use pytest command
    """
    print("=" * 60)
    print("BIS312 - Automated Test Suite")
    print("=" * 60)
    print("\nTo run all tests:")
    print("  pytest test_sample.py -v")
    print("\nTo run specific test class:")
    print("  pytest test_sample.py::TestApp1UserManagement -v")
    print("\nTo generate HTML report:")
    print("  pytest test_sample.py --html=report.html --self-contained-html")
    print("\nTo run with coverage:")
    print("  pytest test_sample.py --cov=. --cov-report=html")
    print("=" * 60)
