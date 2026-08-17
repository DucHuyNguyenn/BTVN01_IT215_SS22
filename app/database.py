from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,Session,DeclarativeBase
from sqlalchemy_utils import database_exists,create_database

DATABASE_URL = "mysql+pymysql://root:Huy2110*@localhost:3306/user_auth_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine,autoflush=False,autocommit=False)

class Base(DeclarativeBase):
    pass

def db_live():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

if not database_exists(DATABASE_URL):
    create_database(DATABASE_URL)


