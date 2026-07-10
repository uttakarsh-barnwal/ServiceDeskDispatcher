# Service Desk Dispatcher (SDD)

Service Desk Dispatcher (SDD) is a professional, high-performance administrative web portal designed for operations managers to track, assign, and dispatch operational service tickets in real-time.

Built with a modern Python backend and a lightweight reactive frontend, SDD features dark/light mode toggles, interactive ticket status updates via asynchronous API endpoints, collapsible details, and real-time statistics monitoring.

---

## 🌟 Tech Stack

*   **Backend:** Python 3.12+ / FastAPI (high-performance ASGI server)
*   **Database:** SQLite (default local setup) or any relational database (PostgreSQL / MariaDB / MySQL) via SQLAlchemy ORM
*   **Frontend:** HTML5 templates rendered via Jinja2, styled with Tailwind CSS (CDN), and driven by Alpine.js for micro-interactions
*   **Authentication:** Secure JWT (JSON Web Tokens) stored in HTTP-Only, SameSite-secured session cookies

---

## 🚀 Quick Start (Local Development)

### 1. Clone & Set Up Directory
Navigate to the root project directory:
```bash
cd TaskManagementSystem
```

### 2. Configure Virtual Environment
Create and activate your Python virtual environment:
```bash
# Create venv
python -m venv .venv

# Activate (Linux / macOS)
source .venv/bin/activate

# Activate (Windows PowerShell)
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
Install the required packages:
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
Copy the example environment configuration file:
```bash
cp .env.example .env
```
Open `.env` and configure your settings. For local development, the default parameters will work out of the box.

### 5. Start the Server
Run the local server using Uvicorn:
```bash
python -m uvicorn main:app --reload
```
Open **[http://127.0.0.1:8000](http://127.0.0.1:8000)** in your browser.

---

## 🔑 Login & Development Notes

In **development mode** (`APP_ENV=development`), the login screen features a helper box displaying pre-seeded login credentials:
*   **Username:** `admin`
*   **Password:** `admin123`

At startup, the database is auto-seeded with:
*   A default admin account.
*   4 active technicians (Alice, Bob, Charlie, and Diana).
*   5 initial mock service tickets in various states.

---

## 🔒 Production Security Hardening

To prepare this application for production use:
1.  **Set Environment:** Configure `APP_ENV=production` in your `.env`.
2.  **Generate a Safe Secret Key:** Replace the `JWT_SECRET` key in `.env` with a secure random key. The application will fail-fast on startup if this variable is missing.
3.  **Disable Demo Seeding:** In production, mock technician and ticket data are never seeded. Default admin accounts are not created unless explicitly defined via `ADMIN_USERNAME` and `ADMIN_PASSWORD` in your environment.
4.  **Cookie Protection:** Enforces `Secure` attributes on login cookies automatically if `APP_ENV=production` is enabled.
5.  **ORM Cascadings:** Configured to handle technician deletions gracefully by setting the ticket's assignment state to `NULL` (returning it to the unassigned pool) rather than deleting the ticket itself.

---

## 🗄️ Relational Database Setup (PostgreSQL / MariaDB / MySQL)

To migrate from the default SQLite backend to a production database, refer to the detailed database integration guide:
👉 **[database_guide.md](database_guide.md)**

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
