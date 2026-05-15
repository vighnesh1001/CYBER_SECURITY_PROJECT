# 🔐 SecureNotes — Secure Note-Taking Application

A hardened, full-stack note-taking application built with **Django REST Framework** and **React (Vite)**, designed to demonstrate defense-in-depth security principles against OWASP Top 10 vulnerabilities.

---

## 📋 Table of Contents

1. [Architecture Overview](#1-architecture-overview)
2. [Security Features](#2-security-features)
3. [Prerequisites](#3-prerequisites)
4. [Local Setup (From Scratch)](#4-local-setup-from-scratch)
   - [Step 1: Clone & Configure the Database](#step-1-clone--configure-the-database)
   - [Step 2: Backend Setup (Django)](#step-2-backend-setup-django)
   - [Step 3: Frontend Setup (React)](#step-3-frontend-setup-react)
   - [Step 4: Run the Application](#step-4-run-the-application)
5. [User Roles & Accounts](#5-user-roles--accounts)
6. [Security Testing Guide](#6-security-testing-guide)
   - [Test 1: XSS (Cross-Site Scripting)](#test-1-xss-cross-site-scripting)
   - [Test 2: SQL Injection (SQLi)](#test-2-sql-injection-sqli)
   - [Test 3: Brute Force Attack Prevention](#test-3-brute-force-attack-prevention)
   - [Test 4: RBAC & IDOR (Privilege Escalation)](#test-4-rbac--idor-privilege-escalation)
   - [Test 5: Session Hijacking (HttpOnly Cookies)](#test-5-session-hijacking-httponly-cookies)
   - [Test 6: CSRF (Cross-Site Request Forgery)](#test-6-csrf-cross-site-request-forgery)
   - [Test 7: Password Hashing (Data at Rest)](#test-7-password-hashing-data-at-rest)
   - [Test 8: Password Complexity Enforcement](#test-8-password-complexity-enforcement)
   - [Test 9: Security Headers (CSP & HTTP Headers)](#test-9-security-headers-csp--http-headers)
7. [Security Architecture Deep Dive](#7-security-architecture-deep-dive)
8. [Automated Security Check](#8-automated-security-check)

---

## 1. Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    CLIENT BROWSER                       │
│   React 18 + Vite (http://localhost:5173)               │
│   • JSX auto-escaping (XSS prevention)                  │
│   • Axios with CSRF token interceptor                   │
└────────────────────────┬────────────────────────────────┘
                         │ HTTP (CORS-controlled)
                         ▼
┌─────────────────────────────────────────────────────────┐
│                   DJANGO BACKEND                        │
│   Django 4.2 + DRF (http://localhost:8000)              │
│   • CookieJWTAuthentication (HttpOnly tokens)           │
│   • RBAC Permission Classes (IsAdmin/IsEditor/IsViewer) │
│   • bleach sanitization (XSS/HTMLi stripping)           │
│   • django-ratelimit (Brute Force protection)           │
│   • CSRF enforcement on all state-changing requests     │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│                  POSTGRESQL DATABASE                    │
│   ORM-mediated queries only (SQL Injection prevention)  │
│   • Argon2 password hashing                             │
└─────────────────────────────────────────────────────────┘
```

---

## 2. Security Features

| Vulnerability | Mitigation |
|---|---|
| Cross-Site Scripting (XSS) | `bleach` server-side sanitization + React JSX auto-escaping |
| SQL Injection (SQLi) | Django ORM with parameterized queries (no raw SQL) |
| Broken Authentication | HttpOnly/Secure/SameSite JWT cookies + Argon2 hashing |
| Brute Force | `django-ratelimit`: max 5 login attempts / minute / IP |
| RBAC / Privilege Escalation | DRF permission classes: `IsAdmin`, `IsEditor`, `IsViewer`, `IsOwner` |
| IDOR | `get_queryset()` filters strictly by `owner=request.user` |
| CSRF | `CsrfViewMiddleware` + `CSRF_TRUSTED_ORIGINS` + `X-CSRFToken` header validation |
| Session Hijacking | `HttpOnly` cookies (invisible to `document.cookie`) |
| Sensitive Data Exposure | `CSRF_COOKIE_HTTPONLY=True`, no tokens in `localStorage` |
| Security Misconfiguration | `django-csp` headers, `X-Frame-Options`, `HSTS` |

---

## 3. Prerequisites

Install the following on the target machine **before** starting:

| Tool | Version | Install Command |
|---|---|---|
| Python | 3.10+ | `sudo apt install python3 python3-pip python3-venv` |
| Node.js | 18+ | `sudo apt install nodejs npm` (or use [nvm](https://github.com/nvm-sh/nvm)) |
| PostgreSQL | 14+ | `sudo apt install postgresql postgresql-contrib` |
| git | Any | `sudo apt install git` |

**Verify installations:**
```bash
python3 --version
node --version
npm --version
psql --version
```

---

## 4. Local Setup (From Scratch)

### Step 1: Clone & Configure the Database

**1a. Clone the repository:**
```bash
git clone <repository-url> Cyber_security_project
cd Cyber_security_project
```

**1b. Start PostgreSQL and create the database:**
```bash
# Start the PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Open the PostgreSQL prompt as the postgres superuser
sudo -u postgres psql
```

**Inside the psql prompt, run these SQL commands:**
```sql
-- Create the database user
CREATE USER django_user WITH PASSWORD 'strong_db_password_123!';

-- Create the database
CREATE DATABASE secure_notes OWNER django_user;

-- Grant all privileges
GRANT ALL PRIVILEGES ON DATABASE secure_notes TO django_user;

-- Exit
\q
```

---

### Step 2: Backend Setup (Django)

**2a. Create a Python virtual environment and activate it:**
```bash
# From the project root: ~/Cyber_security_project/
python3 -m venv venv
source venv/bin/activate
```

> **Note:** Your terminal prompt will change to `(venv)` indicating the environment is active. You must activate the venv every time you open a new terminal.

**2b. Install all Python dependencies:**
```bash
pip install -r requirements.txt
```

**2c. Create the environment configuration file:**

Create a file named `.env` in the project root (`~/Cyber_security_project/.env`) with the following content:

```env
# ==========================================
# DEVELOPMENT CONFIGURATION
# ==========================================

# Set to True for development only. NEVER in production.
DEBUG=True

# A long, random, secret string. Change this!
SECRET_KEY='change-me-to-a-random-50-character-secret-key-here!!'

# Allowed hosts for development
ALLOWED_HOSTS=localhost,127.0.0.1

# Disable HTTPS redirect for local HTTP development
SECURE_SSL_REDIRECT=False

# Database URL — matches the credentials created in Step 1
# Format: postgres://USER:PASSWORD@HOST:PORT/DBNAME
DATABASE_URL=postgres://django_user:strong_db_password_123!@127.0.0.1:5432/secure_notes

# HSTS: 1 year in seconds
SECURE_HSTS_SECONDS=31536000
```

> **Important:** The default PostgreSQL port is `5432`. The `.env` in this repo may say `5433` (Docker port mapping). For a native install, use `5432`.

**2d. Run database migrations:**
```bash
python manage.py migrate
```

**2e. (Optional but recommended) Create an admin superuser:**
```bash
python manage.py createsuperuser
```

Follow the prompts to set a username, email, and password (minimum 12 characters, must contain uppercase, lowercase, numbers, and symbols).

> **Tip:** After creating the superuser, go to `http://localhost:8000/admin/` and manually set its `role` field to `ADMIN`.

---

### Step 3: Frontend Setup (React)

**3a. Navigate to the frontend directory and install Node.js dependencies:**
```bash
cd frontend
npm install
```

**3b. Navigate back to the project root:**
```bash
cd ..
```

---

### Step 4: Run the Application

You need **two separate terminal windows** running simultaneously.

**Terminal 1 — Backend (Django):**
```bash
# In ~/Cyber_security_project/
source venv/bin/activate
python manage.py runserver
```
The API will be available at: `http://localhost:8000`

**Terminal 2 — Frontend (React/Vite):**
```bash
# In ~/Cyber_security_project/frontend/
npm run dev
```
The application UI will be available at: `http://localhost:5173`

**Open your browser and navigate to `http://localhost:5173`**

---

## 5. User Roles & Accounts

The application has three roles with different privileges:

| Role | Can View Notes | Can Create/Edit Notes | Can Delete Notes | Can Manage Users |
|---|:---:|:---:|:---:|:---:|
| `VIEWER` | ✅ (own only) | ❌ | ❌ | ❌ |
| `EDITOR` | ✅ (own only) | ✅ | ✅ (own only) | ❌ |
| `ADMIN` | ✅ (own only) | ✅ | ✅ | ✅ |

**To create test accounts:**
1. Go to `http://localhost:5173`
2. Click **Register**
3. Fill in the form and select the desired role from the dropdown
4. Create at least **one VIEWER** and **one EDITOR** account for security testing

---

## 6. Security Testing Guide

> **Prerequisites for all tests:**
> - Both backend (`python manage.py runserver`) and frontend (`npm run dev`) must be running.
> - Open **Developer Tools** (`F12`) in your browser before each test.
> - Have at least one `VIEWER` and one `EDITOR` account registered.
> - Always use `http://localhost:5173` (not `127.0.0.1`) in the browser.

---

### Test 1: XSS (Cross-Site Scripting)

**Objective:** Prove that malicious JavaScript injected into a note cannot execute in the browser.

**Attack simulated:** *Stored XSS* — the attacker saves a malicious script to the database hoping it executes for every user who views it.

**Steps:**
1. Log in as an `EDITOR` or `ADMIN` account.
2. In the **Create New Note** form, paste this payload into the **Content** field:
   ```
   <script>alert('XSS Successful! Session stolen.');</script>
   <b>Bold Text</b>
   <img src="x" onerror="alert('Image XSS!');">
   ```
3. Set a title (e.g., `XSS Test`) and click **Save Note**.
4. Observe the note displayed on the dashboard.

**Expected Result — Proof of Security:**
- ✅ **No alert boxes appear.**
- ✅ The `<script>` tags are stripped or shown as plain text (`&lt;script&gt;`).
- ✅ The `onerror` attribute on the image is completely removed.

**Verify in Network Tab:**
- Click the `POST /api/notes/` request → **Response** tab.
- The stored `content` field will show the sanitized value — no `<script>` tags present.

**Why it's blocked:**
- **Backend:** `bleach` strips all disallowed HTML tags and attributes before saving to the database.
- **Frontend:** React's JSX renders all values using `textContent` (not `innerHTML`), so even unsanitized content would display as plain text, never execute.

---

### Test 2: SQL Injection (SQLi)

**Objective:** Prove that the login form cannot be bypassed using SQL syntax.

**Attack being simulated:** Classic SQL Injection to bypass authentication entirely.

**Steps:**
1. Log out and go to the **Login** page.
2. In the **Username** field, type exactly:
   ```
   admin' OR '1'='1
   ```
3. In the **Password** field, type any random text (e.g., `wrongpassword`).
4. Click **Login**.

**Expected Result (Proof of Security):**
- ✅ Login **fails** with an "Invalid credentials" error.
- ✅ You are **not** logged in as any user.

**Why it's blocked:**
- Django's ORM uses **parameterized queries**. It treats the entire payload as a literal string value for the `username` field — the SQL syntax characters (`'`, `OR`, `=`) have no special meaning and are not interpreted by the database engine.

---

### Test 3: Brute Force Attack Prevention

**Objective:** Prove that an automated password-guessing script would be blocked after a few attempts.

**Steps:**
1. Stay on the **Login** page (or navigate to it).
2. Enter a **valid username** that exists in the system.
3. Enter an **intentionally wrong password**.
4. Click **Login**. Repeat this **6 times in quick succession** (within 1 minute).
5. On the 6th attempt, watch the **Network tab** in DevTools.

**Expected Result (Proof of Security):**
- ✅ Attempts 1–5 return `HTTP 401 Unauthorized` (wrong password).
- ✅ Attempt 6+ returns `HTTP 429 Too Many Requests` or `HTTP 403 Forbidden`.
- ✅ The response body will say something like `"Rate limit exceeded"`.

**Why it's blocked:**
- `django-ratelimit` monitors the rate of `POST` requests to `/api/auth/login/` by IP address. After 5 failed attempts within 60 seconds, all subsequent requests are rejected until the time window resets.

---

### Test 4: RBAC & IDOR (Privilege Escalation)

**Objective:** Prove that a low-privileged user cannot perform high-privileged actions by bypassing the UI, and cannot access another user's data.

**Attack simulated:** Vertical Privilege Escalation (VIEWER forging an EDITOR action) + IDOR (accessing another user's notes by ID).

#### Part A — Privilege Escalation (VIEWER creating a note)

1. Log in as your **VIEWER** account.
2. Observe that the **Create New Note** form is hidden from the UI.
3. Open DevTools → **Console** tab and run:
   ```javascript
   fetch('http://localhost:8000/api/notes/', {
       method: 'POST',
       credentials: 'include',
       headers: {
           'Content-Type': 'application/json',
           'X-CSRFToken': document.cookie.split('; ').find(row => row.startsWith('csrftoken='))?.split('=')[1]
       },
       body: JSON.stringify({title: 'HACKED', content: 'Bypassed UI!'})
   }).then(res => res.json()).then(data => console.log('RESPONSE:', data));
   ```
4. Check the **Network tab** for the response status.

**Expected Result:**
- ✅ Network tab shows `HTTP 403 Forbidden`.
- ✅ Console prints: `RESPONSE: {detail: "You do not have permission to perform this action."}`
- ✅ No note named `HACKED` appears on the dashboard.

#### Part B — IDOR (Accessing another user's note by ID)

1. Still logged in as **VIEWER**, run in the Console:
   ```javascript
   fetch('http://localhost:8000/api/notes/1/', {
       credentials: 'include'
   }).then(res => { console.log('Status:', res.status); return res.json(); }).then(console.log);
   ```

**Expected Result:**
- ✅ Returns `HTTP 404 Not Found` — the note is completely invisible to this user.
- ✅ The VIEWER cannot even confirm that note ID 1 exists.

**Why it's blocked:**
- `IsEditorOrReadOnly` permission rejects all write operations for `VIEWER` role at the server level — UI hiding is not the only defense.
- `get_queryset()` in `NoteViewSet` filters by `owner=request.user` — users can only query their own notes, so foreign note IDs return 404 instead of a forbidden error, preventing enumeration.

---

### Test 5: Session Hijacking (HttpOnly Cookies)

**Objective:** Prove that an attacker who successfully injects JavaScript (via XSS) still cannot steal the user's session tokens.

**Attack being simulated:** An attacker's XSS payload tries to exfiltrate session cookies via `document.cookie`.

**Steps:**
1. Log in with **any valid account**.
2. Open DevTools → **Console** tab.
3. Run this command — it's exactly what an XSS payload would try to do:
   ```javascript
   console.log("Stolen cookies:", document.cookie);
   ```

**Expected Result (Proof of Security):**
- ✅ The console prints `Stolen cookies:` followed by an **empty string** or only the `csrftoken`.
- ✅ The `access_token` and `refresh_token` are **completely invisible** to JavaScript.

**Why it's blocked:**
- The JWT tokens are set with the `HttpOnly` flag. This is a browser-enforced security directive that completely hides the cookie from the JavaScript `document.cookie` API. There is no JavaScript code that can read an HttpOnly cookie — it is a zero-day proof security guarantee.
- Even if an XSS attack were successful, the attacker's malicious script would return an empty string and fail to steal the session.

> **Bonus verification:** Open DevTools → **Application** tab → **Cookies** → `http://localhost:8000`. Find the `access_token` cookie row — the **HttpOnly** column will show ✅ checked.

---

### Test 6: CSRF (Cross-Site Request Forgery)

**Objective:** Prove that a malicious external website cannot trick a logged-in user's browser into sending forged requests.

**Attack simulated:** A malicious site hosts a form that secretly submits a POST request to the API using the victim's session cookies.

#### Part A — Verify X-CSRFToken is sent by the legitimate frontend

1. Log in as an `EDITOR` account.
2. Open DevTools → **Network** tab.
3. Create a new note and click **Save Note**.
4. Click the `POST` request to `/api/notes/` in the Network tab.
5. Scroll to **Request Headers**.

**Expected Result:**
- ✅ `X-CSRFToken: <long cryptographic string>` is present in the headers.

#### Part B — Simulate a forged cross-origin request (without the token)

1. Open DevTools → **Console** tab and run:
   ```javascript
   fetch('http://localhost:8000/api/notes/', {
       method: 'POST',
       credentials: 'include',
       headers: { 'Content-Type': 'application/json' },
       body: JSON.stringify({title: 'CSRF Attack', content: 'Forged!'})
   }).then(res => res.json()).then(data => console.log('RESPONSE:', data));
   ```

**Expected Result — Proof of Security:**
- ✅ Returns `HTTP 403 Forbidden`.
- ✅ Console prints: `RESPONSE: {detail: "CSRF Failed: CSRF token missing or incorrect."}`

**Why it's blocked:**
- Every state-changing request must include a valid `X-CSRFToken` header. An attacker on a different origin cannot read the CSRF token (HttpOnly + SameSite prevent it), so they cannot forge a valid request.
- `SameSite=Lax` cookies prevent session cookies from being sent on cross-site navigations, adding a second independent CSRF defense.

---

### Test 7: Password Hashing (Data at Rest)

**Objective:** Prove that passwords are never stored as plaintext and that Argon2id (best-in-class) hashing is used.

#### Step 1 — Register a test account

1. Go to `http://localhost:5173` → **Register**.
2. Create an account: username `demouser`, password `Demo@12345678`, role `VIEWER`.

#### Step 2 — View the hash in Django Admin

1. Open `http://localhost:8000/admin/` and log in as your superuser.
2. Go to **Users** → click `demouser`.
3. Scroll to the **Password** field.

**Expected Result — Proof of Security:**
```
argon2$argon2id$v=19$m=65536,t=3,p=4$<RANDOM_SALT>$<HASH>==
```
- ✅ The original password `Demo@12345678` is **nowhere** in this string.
- ✅ The prefix `argon2$argon2id` confirms Argon2id is in use.

| Part | Meaning |
|---|---|
| `argon2id` | Most secure variant (hybrid Argon2i + Argon2d) |
| `m=65536` | Requires 64 MB RAM per guess — GPU-resistant |
| `t=3` | 3 computation iterations |
| `<RANDOM_SALT>` | Unique per-user random value |
| `<HASH>` | The irreversible output |

#### Step 3 — Prove salting (same password → different hashes)

1. Create a second account `demouser2` with the **same** password `Demo@12345678`.
2. Compare the `password` fields of both users in Django Admin.

**Expected Result:**
- ✅ Both start with `argon2$argon2id$...` but the salt and hash are **completely different strings**.

#### Step 4 — Verify via Django shell

```bash
source venv/bin/activate
python manage.py shell
```

```python
from users.models import CustomUser
user = CustomUser.objects.get(username='demouser')

print(user.password)                          # Shows raw Argon2 hash
print(user.check_password('Demo@12345678'))   # → True  ✅
print(user.check_password('wrongpassword'))   # → False ✅

from django.contrib.auth.hashers import identify_hasher
print(identify_hasher(user.password).algorithm)  # → argon2 ✅
```

Type `exit()` to quit.

#### Step 5 — Verify directly in PostgreSQL

```bash
sudo -u postgres psql -d secure_notes
```
```sql
SELECT username, password FROM users_customuser ORDER BY id DESC LIMIT 5;
\q
```
- ✅ The `password` column contains only Argon2 hashes — no plaintext anywhere in the database.

#### Step 6 — Show the configuration in code

Open `secure_notes_backend/settings.py` lines 109–114:

```python
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',  # PRIMARY — strongest
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',  # Fallback
    ...
]
```

> **Note for examiner:** Django's default is PBKDF2 (`pbkdf2_sha256$...`). This project explicitly overrides it to use Argon2id — the PHC winner recommended by OWASP, NIST, and IETF RFC 9106. Argon2id requires 64 MB RAM per guess, making GPU brute force attacks orders of magnitude more expensive than PBKDF2.

---

### Test 8: Password Complexity Enforcement

**Objective:** Prove that weak passwords are rejected at registration, ensuring the hash input is hard to guess.

**Steps:**

1. Go to `http://localhost:5173` → **Register**.
2. Try each weak password and confirm the error message:

| Weak Password | Expected Error |
|---|---|
| `password` | Too short (minimum 12 characters) |
| `password12345` | Must contain at least one uppercase letter |
| `Password12345` | Must contain at least one special character |
| `SHORT1!` | Too short (minimum 12 characters) |
| `alllowercase12!` | Must contain at least one uppercase letter |

3. Show a successful registration with: `Demo@12345678` ✅

**Code reference — `users/validators.py`:**
```python
class ComplexPasswordValidator:
    def validate(self, password, user=None):
        if not re.search(r'[A-Z]', password):
            raise ValidationError("Must contain at least one uppercase letter.")
        if not re.search(r'[a-z]', password):
            raise ValidationError("Must contain at least one lowercase letter.")
        if not re.search(r'[0-9]', password):
            raise ValidationError("Must contain at least one number.")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise ValidationError("Must contain at least one special character.")
```

> Hashing alone is not sufficient — if a user picks `password123`, an attacker can hash common passwords and find a match. Complexity requirements ensure the hash input itself is hard to guess.

---

### Test 9: Security Headers (CSP & HTTP Headers)

**Objective:** Prove that the server sends hardened HTTP security headers that protect against clickjacking, MIME sniffing, and content injection.

**Steps:**

1. Log in and open DevTools → **Network** tab.
2. Click any request to `localhost:8000` (e.g., `GET /api/auth/me/`).
3. Scroll to **Response Headers**.

**Expected Headers:**

| Header | Value | Protection Against |
|---|---|---|
| `X-Frame-Options` | `DENY` | Clickjacking attacks |
| `X-Content-Type-Options` | `nosniff` | MIME type sniffing |
| `Content-Security-Policy` | `default-src 'self'; ...` | XSS via resource injection |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | Information leakage |
| `Strict-Transport-Security` | `max-age=31536000` | SSL stripping (HSTS) |

**Alternative — verify with curl in terminal:**
```bash
curl -I http://localhost:8000/api/auth/csrf/
```

**Why it matters:**
- `X-Frame-Options: DENY` — prevents embedding this app in an `<iframe>` on a malicious site (Clickjacking defense).
- `Content-Security-Policy` — instructs the browser to only load scripts from trusted origins, providing a browser-enforced XSS defense even if sanitization is bypassed.
- `HSTS` — forces browsers to always use HTTPS for this domain for 1 year, preventing SSL stripping attacks.

---

### Test 7: File Upload Attack Mitigation

**Objective:** Verify that an attacker cannot upload executable scripts to achieve Remote Code Execution (RCE) or crash the server with oversized files.

**Attack simulated:** Malicious file upload — attacker renames `exploit.py` or `shell.php` to `exploit.png` (extension spoofing), or uploads a multi-GB file to exhaust disk/memory (DoS).

#### Part A — Attempt to upload a disallowed file type

1. Log in as an `EDITOR` account and open the **Create New Note** form.
2. Click the **Attach File** input.
3. Try to select a file with a disallowed extension such as:
   - `exploit.py`
   - `shell.php`
   - `malware.exe`
   - `script.js`

**Expected Result — Frontend validation:**
- ✅ The file input immediately shows the error: `Extension ".py" is not allowed. Only .jpg, .jpeg, .png, .pdf are accepted.`
- ✅ The **Save Note** button is disabled until the error is cleared.
- ✅ No network request is sent.

#### Part B — Attempt to upload an oversized file

1. Create a dummy file larger than 5 MB (e.g., using: `dd if=/dev/zero of=/tmp/bigfile.jpg bs=1M count=10` in terminal).
2. Try to attach it in the Create Note form.

**Expected Result — Frontend validation:**
- ✅ Error shown: `File too large: 10.0 MB. Maximum is 5 MB.`
- ✅ No network request is sent.

#### Part C — Bypass the UI and hit the API directly (extension spoofing)

1. Create a Python script renamed as a PNG: `cp /etc/passwd /tmp/exploit.png`
2. In DevTools Console, run:
   ```javascript
   const formData = new FormData();
   formData.append('title', 'test');
   formData.append('content', 'test');
   // Fetch the fake PNG and attach it
   const resp = await fetch('/tmp/exploit.png');  // local only for demo
   ```
3. Alternatively, use `curl` from a terminal to simulate the direct API attack:
   ```bash
   curl -X POST http://localhost:8000/api/notes/ \
     -b "access_token=<your_token>" \
     -H "X-CSRFToken: <your_csrf_token>" \
     -F "title=hacked" \
     -F "content=rce test" \
     -F "file_attachment=@/tmp/exploit.png"
   ```

**Expected Result — Backend validation:**
- ✅ Returns `HTTP 400 Bad Request`.
- ✅ Response body: `{"file_attachment": ["File content does not match an allowed type. Detected: 'application/octet-stream'."]}`
- ✅ No file is written to disk.

**Why it's secure:**
- **Layer 1 (Frontend):** Extension whitelist and size check reject invalid files immediately, improving UX and reducing server load.
- **Layer 2 (Backend — Extension):** `NoteSerializer.validate_file_attachment()` re-checks the extension against the whitelist regardless of what the browser sends.
- **Layer 3 (Backend — Magic Bytes):** The serializer reads the first 2 KB of the file and inspects the actual binary magic bytes (JPEG: `\xff\xd8`, PNG: `\x89PNG`, PDF: `%PDF`). A renamed Python script or PHP shell will not match any of these signatures and is rejected.
- **Layer 4 (Storage):** Uploaded files are stored in `media/attachments/<user_id>/` — a directory outside the application code tree. In production, the web server (Nginx) serves this directory as static content only; the application server (Gunicorn) never executes files from it.

---

### Test 8: Data-at-Rest Security Verification (Password Hashing)

**Objective:** Prove that credentials and sensitive records are unreadable inside the physical database layer.

#### Step 1 — Register a test account

1. Go to `http://localhost:5173` → **Register**.
2. Create: username `demouser`, password `Demo@12345678`, role `VIEWER`.

#### Step 2 — Query the database directly

Open a terminal and connect to PostgreSQL:

```bash
sudo -u postgres psql -d secure_notes
```

Run:
```sql
SELECT username, password FROM users_customuser ORDER BY id DESC LIMIT 5;
\q
```

**Expected Result — Proof of Security:**
- ✅ The `password` column shows a string like:
  ```
  argon2$argon2id$v=19$m=65536,t=3,p=4$<SALT>$<HASH>==
  ```
- ✅ The plaintext `Demo@12345678` does **not** appear anywhere.
- ✅ Every user's hash is different, even if they used the same password (unique salts).

#### Step 3 — Verify via Django Admin

1. Open `http://localhost:8000/admin/` → **Users** → click `demouser`.
2. Scroll to the **Password** field.
3. You will see the full `argon2$argon2id$...` hash string, not the original password.

#### Step 4 — Verify one-way nature in Django shell

```bash
source venv/bin/activate
python manage.py shell
```
```python
from users.models import CustomUser
u = CustomUser.objects.get(username='demouser')
print(u.check_password('Demo@12345678'))  # → True  ✅
print(u.check_password('wrongpassword'))  # → False ✅
# There is no decrypt/reverse function — only check_password() works
```
Type `exit()` to quit.

**Why it's secure:**
- The application never writes raw passwords to storage. It processes them using **Argon2id** — a one-way, memory-hard cryptographic hashing function (64 MB RAM per computation). A unique random salt is generated per user, defeating rainbow table attacks. Even if the entire database were stolen, it would be computationally infeasible to recover the original passwords.

---

### Test 9: Data-in-Transit (HTTPS/TLS) Configuration Audit

**Objective:** Demonstrate that the application is natively configured to enforce encrypted communication in a production deployment.

#### Step 1 — Open the configuration file

Open `secure_notes_backend/settings.py` and scroll to the bottom — locate the **PRODUCTION HTTPS SECURITY TOGGLE** section.

#### Step 2 — Read the production flag

You will see this block:

```python
USE_HTTPS_PROD = env.bool('SECURE_SSL_REDIRECT', default=False)

if USE_HTTPS_PROD:
    SECURE_SSL_REDIRECT = True          # Force HTTP → HTTPS redirect
    SESSION_COOKIE_SECURE = True        # Session cookie sent over HTTPS only
    CSRF_COOKIE_SECURE = True           # CSRF cookie sent over HTTPS only
    SECURE_HSTS_SECONDS = 31536000      # HSTS: 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_REFERRER_POLICY = "same-origin"
else:
    # Local development: keep cookies accessible over plain HTTP
    SECURE_SSL_REDIRECT = False
    SESSION_COOKIE_SECURE = False
    CSRF_COOKIE_SECURE = False
```

**Expected Result — Proof of Security:**
- ✅ `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, and `CSRF_COOKIE_SECURE` are explicitly mapped under the production flag.
- ✅ `SECURE_HSTS_SECONDS = 31536000` is set — browsers will refuse plain HTTP for 1 year once visited over HTTPS.
- ✅ Flipping `SECURE_SSL_REDIRECT=True` in the `.env` file activates all production protections without any code change.

#### Step 3 — Verify Django's deployment checklist

```bash
source venv/bin/activate
python manage.py check --deploy 2>&1 | head -40
```

This command lists any remaining hardening recommendations. In a live production setup with `DEBUG=False` and `SECURE_SSL_REDIRECT=True`, all critical checks will pass.

**Why it's secure:**
- Turning these flags on instructs the browser to drop unencrypted channels entirely and forces all session tokens to be transmitted exclusively over TLS-encrypted connections. Without HTTPS, tokens transmitted over plain HTTP can be intercepted by a network-level attacker using tools like Wireshark (a Man-in-the-Middle attack). The `HSTS` header makes this protection permanent — even if a user types `http://` manually, the browser upgrades it automatically.

---

## 7. Security Architecture Deep Dive

### Password Hashing: Argon2
All passwords are hashed using **Argon2id**, the winner of the Password Hashing Competition. It is designed to be memory-hard, making GPU-based brute force attacks computationally impractical.

```python
# settings.py
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',  # Primary
    ...
]
```

### Password Complexity Rules
Registration enforces:
- Minimum 12 characters
- At least 1 uppercase letter
- At least 1 lowercase letter
- At least 1 digit
- At least 1 special character (`@`, `!`, `#`, etc.)

### Content Security Policy (CSP)
The `django-csp` middleware automatically adds `Content-Security-Policy` HTTP headers to every response. These headers instruct the browser to only execute scripts from trusted sources, providing a strong secondary defense against XSS even if a payload bypasses sanitization.

### Security Headers
Every response includes:
- `X-Content-Type-Options: nosniff` — prevents MIME type sniffing
- `X-Frame-Options: DENY` — prevents clickjacking
- `Referrer-Policy: strict-origin-when-cross-origin` — limits information leakage

---

## 8. Automated Security Check

The project includes a `check_security.py` script that programmatically audits the Django settings for common misconfigurations.

```bash
# Activate the virtual environment first
source venv/bin/activate

# Run the security audit
python check_security.py
```

This script checks for:
- `DEBUG` mode status
- `SECRET_KEY` strength
- HTTPS enforcement settings
- Cookie security flags (`HttpOnly`, `Secure`, `SameSite`)
- HSTS configuration
- CORS and CSRF trusted origins
- Installed security middleware

---

## Project File Structure

```
Cyber_security_project/
├── manage.py
├── requirements.txt
├── .env                          ← Your local config (DO NOT commit to git)
├── check_security.py             ← Automated security audit script
│
├── secure_notes_backend/
│   ├── settings.py               ← All Django settings & security config
│   └── urls.py
│
├── users/
│   ├── models.py                 ← CustomUser with ROLE_CHOICES
│   ├── views.py                  ← Login, Register, Logout, CSRF endpoints
│   ├── serializers.py            ← Input validation for registration
│   ├── authentication.py         ← CookieJWTAuthentication with CSRF enforcement
│   ├── permissions.py            ← IsAdmin, IsEditor, IsViewer, IsOwner, IsEditorOrReadOnly
│   └── validators.py             ← ComplexPasswordValidator
│
├── notes/
│   ├── models.py                 ← Note model
│   ├── serializers.py            ← NoteSerializer with bleach sanitization
│   ├── views.py                  ← NoteViewSet (RBAC + IDOR protection)
│   └── urls.py
│
└── frontend/
    ├── package.json
    └── src/
        ├── api/
        │   └── axios.js          ← Axios instance with CSRF interceptor
        ├── contexts/
        │   └── AuthContext.jsx   ← Global auth state management
        └── pages/
            ├── Login.jsx
            ├── Register.jsx
            └── Dashboard.jsx
```

---

## ⚠️ Important Notes

- **Never commit `.env` to git.** Add it to `.gitignore`.
- **For production:** Set `DEBUG=False`, `SECURE_SSL_REDIRECT=True`, use a real `SECRET_KEY`, and deploy behind Nginx/Gunicorn with a valid TLS certificate.
- **Always use `http://localhost`** (not `http://127.0.0.1`) in your browser to ensure CORS and cookie domain matching works correctly.
