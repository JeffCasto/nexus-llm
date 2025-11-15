"""Database initialization script"""
from app.db.database import Base, engine
from app.db.models import Model, TelemetryLog


def init_db():
    """Create all tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


if __name__ == "__main__":
    init_db()
