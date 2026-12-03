import copy
from datetime import date, datetime
from sqlalchemy import JSON, Date, DateTime, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

DATABASE_URL = "mysql+pymysql://root:mysql@localhost:3306/meeting_db"
engine = create_engine(
    DATABASE_URL, echo=False
)


class Base(DeclarativeBase):
    pass


class Meeting(Base):
    __tablename__ = "meeting"
    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100))
    meeting_date: Mapped[date] = mapped_column(Date)
    attendees: Mapped[list] = mapped_column(JSON)
    summary: Mapped[str] = mapped_column(Text)
    # deci
