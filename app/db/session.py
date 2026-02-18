from sqlalchemy import create_engine, Integer, String, Float
from sqlalchemy.orm import DeclarativeBase, sessionmaker

engine = create_engine("sqlite:///dev.db")

DbSession = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = DbSession()
    try: 
        yield db
    finally:
        db.close()




