import os
import django
import sys
from django.test.client import Client

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'secure_notes_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from notes.models import Note

User = get_user_model()

def print_pass(msg):
    print(f"[\033[92mPASS\033[0m] {msg}")

def print_fail(msg):
    print(f"[\033[91mFAIL\033[0m] {msg}")
    sys.exit(1)

def run_security_checks():
    print("\n" + "="*50)
    print("   SECURE NOTE-TAKING APP - SECURITY AUDIT")
    print("="*50 + "\n")

    client = Client(SERVER_NAME='localhost')

    # 1. Data Integrity & Storage (Argon2 Hashing)
    print("Running Check: Data Integrity & Password Storage")
    username = "audit_user"
    password = "SuperStrongPassword123!"
    
    # Clean up if exists
    User.objects.filter(username=username).delete()
    
    user = User.objects.create_user(username=username, password=password, role='VIEWER')
    
    # Check if hash starts with argon2 signature
    if user.password.startswith('argon2'):
        print_pass("Passwords are securely hashed using Argon2.")
    else:
        print_fail("Passwords are not hashed with Argon2!")

    # 2. XSS Resilience (Bleach Sanitization)
    print("\nRunning Check: XSS Resilience (Backend Sanitization)")
    # Login to get JWT
    client.post('/api/auth/login/', {'username': username, 'password': password})
    
    malicious_content = "<script>alert('pwned')</script><b>Test</b>"
    response = client.post('/api/notes/', {
        'title': 'XSS Test',
        'content': malicious_content
    })
    
    if response.status_code == 201:
        note_content = response.json()['content']
        if '<script>' not in note_content and 'alert' in note_content: # bleach escapes it
            print_pass("XSS Payload successfully sanitized. HTML tags stripped/escaped.")
        else:
            print_fail("XSS Payload was NOT sanitized!")
    else:
        print_fail(f"Failed to create note: {response.content}")

    # 3. IDOR / RBAC Constraints
    print("\nRunning Check: IDOR / RBAC Constraints")
    admin_user = User.objects.create_user(username="audit_admin", password=password, role='ADMIN')
    admin_note = Note.objects.create(title="Admin Secret", content="Secret", owner=admin_user)
    
    # The current client is logged in as `audit_user` (VIEWER). Try to GET the admin's note.
    response = client.get(f'/api/notes/{admin_note.id}/')
    if response.status_code in [403, 404]:
        print_pass("IDOR blocked. Users cannot access notes they do not own.")
    else:
        print_fail(f"IDOR Vulnerability! Viewer could access Admin's note. Status: {response.status_code}")

    # 4. Brute Force Protection (Rate Limiting)
    print("\nRunning Check: Brute Force Protection (django-ratelimit)")
    client.logout()
    
    # Our rate limit is 5/m. Let's send 6 login requests.
    failed_due_to_ratelimit = False
    for i in range(6):
        response = client.post('/api/auth/login/', {'username': 'audit_user', 'password': 'wrongpassword'})
        if response.status_code == 403: # ratelimit blocks with 403 by default
            failed_due_to_ratelimit = True
            break
            
    if failed_due_to_ratelimit:
        print_pass("Brute Force prevented. Rate Limiting blocked the 6th login attempt.")
    else:
        print_fail("Rate Limiting failed! Allowed 6 consecutive failed logins without blocking.")

    print("\n" + "="*50)
    print("   ALL SECURITY CHECKS PASSED. SYSTEM SECURE.")
    print("="*50 + "\n")

    # Clean up
    User.objects.filter(username__in=["audit_user", "audit_admin"]).delete()

if __name__ == "__main__":
    run_security_checks()
