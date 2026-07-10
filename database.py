import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
import bcrypt

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///sdd.db")

# SQLite multithreading compatibility for FastAPI
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_password_hash(password: str) -> str:
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        password_bytes = plain_password.encode('utf-8')
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except Exception:
        return False

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    # Import models here to register them with Base metadata and avoid circular imports
    from models import AdminUser, Technician, ServiceTicket
    
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if database is already seeded
        app_env = os.getenv("APP_ENV", "development").lower()
        
        if db.query(AdminUser).first() is None:
            if app_env == "production":
                admin_username = os.getenv("ADMIN_USERNAME")
                admin_password = os.getenv("ADMIN_PASSWORD")
                if admin_username and admin_password:
                    print("Seeding database with production admin from environment variables...")
                    admin = AdminUser(
                        username=admin_username,
                        hashed_password=get_password_hash(admin_password)
                    )
                    db.add(admin)
                    db.commit()
                else:
                    print("WARNING: Skipping automatic admin seeding in production. "
                          "Please set ADMIN_USERNAME and ADMIN_PASSWORD environment variables.")
            else:
                print("Seeding database with default admin for development...")
                admin = AdminUser(
                    username="admin",
                    hashed_password=get_password_hash("admin123")
                )
                db.add(admin)
                db.commit()
            
        # Seed mock data (technicians & tickets) ONLY in development/local environments
        if app_env != "production" and db.query(Technician).first() is None:
            print("Seeding database with technicians...")
            techs = [
                Technician(
                    name="Alice Vance",
                    email="alice@sdd.com",
                    phone="555-0101",
                    specialization="Network Security",
                    status="Active"
                ),
                Technician(
                    name="Bob Smith",
                    email="bob@sdd.com",
                    phone="555-0102",
                    specialization="Hardware Diagnostics",
                    status="Active"
                ),
                Technician(
                    name="Charlie Brown",
                    email="charlie@sdd.com",
                    phone="555-0103",
                    specialization="Software Deployment",
                    status="Active"
                ),
                Technician(
                    name="Diana Prince",
                    email="diana@sdd.com",
                    phone="555-0104",
                    specialization="System Integration",
                    status="Active"
                )
            ]
            for tech in techs:
                db.add(tech)
            db.commit()
            
            # Fetch tech IDs to assign tickets
            tech_map = {tech.name: tech.id for tech in db.query(Technician).all()}
            
            print("Seeding database with service tickets...")
            tickets = [
                ServiceTicket(
                    title="VPN connectivity issue in Server Room B",
                    description="Several operations managers are unable to connect to the VPN since this morning's firmware upgrade.",
                    priority="High",
                    status="In Progress",
                    assigned_tech_id=tech_map["Alice Vance"]
                ),
                ServiceTicket(
                    title="Replace bad RAM on workstations 4 and 9",
                    description="Workstations 4 and 9 are experiencing frequent blue screens. Diagnostics showed RAM hardware failure.",
                    priority="Medium",
                    status="Open",
                    assigned_tech_id=tech_map["Bob Smith"]
                ),
                ServiceTicket(
                    title="Deploy software patch for CRM system",
                    description="Schedule and deploy minor update patch for the Salesforce integration component.",
                    priority="Low",
                    status="Open",
                    assigned_tech_id=tech_map["Charlie Brown"]
                ),
                ServiceTicket(
                    title="Configure new workstation for marketing manager",
                    description="Set up Windows, install Adobe Creative Cloud suite, and map network drives.",
                    priority="Medium",
                    status="Resolved",
                    assigned_tech_id=tech_map["Diana Prince"]
                ),
                ServiceTicket(
                    title="Wi-Fi outage in South Wing",
                    description="Access points AP-12 and AP-13 are offline. Switch port configuration is verified as correct; physical inspection needed.",
                    priority="High",
                    status="Open",
                    assigned_tech_id=tech_map["Alice Vance"]
                )
            ]
            for ticket in tickets:
                db.add(ticket)
            db.commit()
            print("Database seeding completed successfully.")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        db.close()
