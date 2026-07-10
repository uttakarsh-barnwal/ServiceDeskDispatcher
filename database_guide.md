# Service Desk Dispatcher (SDD) - Local SQL Database Connection Guide

This guide explains how to migrate the SDD application database from the default SQLite backend to a local production-grade SQL relational database like **PostgreSQL** or **MySQL**.

Because the project utilizes SQLAlchemy ORM with a robust startup seeding lifespan hook, the table structures will be auto-generated and seeded upon connecting to the new database.

---

## Option 1: PostgreSQL Setup

### Step 1: Install PostgreSQL Driver
FastAPI and SQLAlchemy communicate with PostgreSQL via the `psycopg2` driver. Install it using pip:
```bash
pip install psycopg2-binary
```
*(Alternatively, append `psycopg2-binary>=2.9.9` to your `requirements.txt` file and run `pip install -r requirements.txt`).*

### Step 2: Create a Local PostgreSQL Database
Open your PostgreSQL shell (`psql` or pgAdmin) and run:
```sql
CREATE DATABASE sdd;
```

### Step 3: Configure `.env`
Open your `.env` file in the project root and change the `DATABASE_URL` line:
```ini
# PostgreSQL Connection Syntax: postgresql://[user]:[password]@[host]:[port]/[database]
DATABASE_URL=postgresql://postgres:secretpassword@localhost:5432/sdd
```
*Replace `postgres` and `secretpassword` with your local PostgreSQL credentials.*

---

## Option 2: MySQL Setup

### Step 1: Install MySQL Driver
SQLAlchemy communicates with MySQL via the `pymysql` driver. Install it using pip:
```bash
pip install pymysql
```
*(Alternatively, append `pymysql>=1.1.0` to your `requirements.txt` file and run `pip install -r requirements.txt`).*

### Step 2: Create a Local MySQL Database
Open your MySQL client shell (`mysql -u root -p`) and run:
```sql
CREATE DATABASE sdd CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### Step 3: Configure `.env`
Open your `.env` file in the project root and change the `DATABASE_URL` line:
```ini
# MySQL Connection Syntax: mysql+pymysql://[user]:[password]@[host]:[port]/[database]
DATABASE_URL=mysql+pymysql://root:secretpassword@localhost:3306/sdd
```
*Replace `root` and `secretpassword` with your local MySQL credentials.*

---

## Option 3: MariaDB Setup

MariaDB is a popular community-developed fork of MySQL and is the default option on many Linux distributions (like Arch Linux). Because it is fully wire-compatible with MySQL, you can connect using either the pure-Python `pymysql` driver (recommended for easy setup) or the native `mariadb` driver.

### Step 1: Install Driver
The pure-Python driver is easiest to install and does not require compiling native C libraries:
```bash
pip install pymysql
```
*(Alternatively, if you prefer the native driver, install it with `pip install mariadb`. Note that this requires the system's `libmariadb` package to compile).*

### Step 2: Create a Local MariaDB Database
Log into your local MariaDB shell (`mariadb -u root -p` or `mysql -u root -p`) and run:
```sql
CREATE DATABASE sdd CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### Step 3: Configure `.env`
Open your `.env` file in the project root and change the `DATABASE_URL` line.

**Using MySQL protocol (recommended/simplest):**
```ini
# Syntax: mysql+pymysql://[user]:[password]@[host]:[port]/[database]
DATABASE_URL=mysql+pymysql://root:secretpassword@127.0.0.1:3306/sdd
```

**Using Native MariaDB protocol:**
```ini
# Syntax: mariadb+mariadbconnector://[user]:[password]@[host]:[port]/[database]
DATABASE_URL=mariadb+mariadbconnector://root:secretpassword@127.0.0.1:3306/sdd
```
*Replace `root` and `secretpassword` with your local MariaDB credentials.*

---

## Step 4: Run the Server and Verify Connection

Once your `.env` has been updated with either URL format, simply start the server:
```bash
python -m uvicorn main:app --reload
```

Upon starting, FastAPI will:
1. Detect that the connection database schema is empty.
2. Automatically create all necessary tables (`admin_users`, `technicians`, and `service_tickets`) using the SQLAlchemy metadata definitions in `models.py`.
3. Auto-seed the database with the default admin (`admin` / `admin123`) and initial technician/ticket mock records.

Verify that the application launches successfully without database errors by visiting `http://127.0.0.1:8000/`.
