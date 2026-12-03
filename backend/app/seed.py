from sqlalchemy import select

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.models import User
from app.security import hash_password


def create_admin():
    Base.metadata.create_all(bind=engine)
    if not settings.admin_email or not settings.admin_password:
        print("Set ADMIN_EMAIL and ADMIN_PASSWORD in .env first")
        return
    with SessionLocal() as db:
        email = settings.admin_email.lower()
        if db.scalar(select(User).where(User.email == email)):
            print("Admin already exists, nothing changed")
            return
        db.add(User(name=settings.admin_name, email=email,
                    password_hash=hash_password(settings.admin_password), is_admin=True))
        db.commit()
        print("Admin created")


if __name__ == "__main__":
    create_admin()