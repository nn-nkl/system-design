from typing import List
from typing import Annotated, Iterator
from sqlalchemy import ForeignKey,UniqueConstraint

from fastapi import Depends, FastAPI
from sqlalchemy import create_engine,select,join
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker
from typing import Any
from pydantic import BaseModel
from datetime import date as Date
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.dialects.postgresql import insert

from sqlalchemy.orm import Mapped, mapped_column
from env import DB_HOST, DB_NAME, DB_PORT, PASSWORD, USERNAME





def get_postgres_url(
    *, username: str, password: str, db_host: str, db_name: str, db_port: str
) -> str:
    return f"postgresql+psycopg://{username}:{password}@{db_host}:{db_port}/{db_name}"



BASE_DATABASE_URL = get_postgres_url(
    username=USERNAME,
    password=PASSWORD,
    db_host=DB_HOST,
    db_port=DB_PORT,
    db_name=DB_NAME,
)


_db_engine = create_engine(BASE_DATABASE_URL, echo=False)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_db_engine)


def get_db() -> Iterator[Session]:
    db = SessionLocal()

    try:
        yield db
    except SQLAlchemyError:
        db.rollback()
        raise
    finally:
        db.close()


class Base(DeclarativeBase):
    def as_dict(self) -> dict[Any, Any]:
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


DatabaseDep = Annotated[Session, Depends(get_db)]


class Stock(Base):
    __tablename__ = "stock_data"
    id: Mapped[int] = mapped_column(primary_key=True)
    identifier:Mapped[str]
    date:Mapped[Date]
    VWAP:Mapped[float]

    __table_args__ = (
            UniqueConstraint("identifier","date",name="uq_stock_market_data_identifier_date")
        ),

class CreateStock(BaseModel):
    identifier:str
    date:Date
    VWAP:float
app = FastAPI()


def get_person_details(db: Session,date:Date,indices:str):
   
    res = (
        db.scalars(
            select(Stock).
            where(Stock.date==date)
        )
    ).all()
    return res

def create_stock(db:Session,payload:CreateStock):
    stmt = (
        insert(Stock)
        .values(**payload.model_dump())
        .on_conflict_do_nothing(index_elements=["identifier", "date"])
        .returning(Stock.id)
    )

    result = db.execute(stmt)
    db.commit()
    return result.scalar_one_or_none()  


@app.get("/indexTrackerApi")
async def read_items(db: DatabaseDep,date:Date,indices:str|None=None):
    return get_person_details(db,date,indices)


@app.post("/indexTrackerApi")
async def create_items(db: DatabaseDep,data:CreateStock):
    return create_stock(db,data)



