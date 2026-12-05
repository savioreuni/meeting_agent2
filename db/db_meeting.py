import copy
import os
from datetime import date, datetime
from sqlalchemy import JSON, Date, DateTime, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL이 설정되지 않았습니다. .env.example을 참고해 .env를 만들어 주세요.")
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
    decisions: Mapped[list] = mapped_column(JSON)
    action_items: Mapped[list] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now)


MeetingTable = Meeting
SessionLocal = sessionmaker(autoflush=False, bind=engine)
# 세션 생성, autoflush -> 자동 반영


def create_table():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    create_table()
    db = SessionLocal()
    try:
        row = MeetingTable(
            title="회의록 작업 중",
            meeting_date=date(2026, 12, 4),
            attendees=["서강준", "송강"],
            summary="오늘 점심 식사 메뉴 고르기",
            decisions=["마라탕이 좋은지", "엽떡이 좋은지"],
            action_items=[{"owner": "서강준", "task": "저녁 메뉴 정하기", "due": None}]
        )
        # print(row.id)  # 저장 전이면 None
        # db.add(row)  # row라고 넣어줘야함!! add -> commit -> refresh
        # db.commit()
        # db.refresh(row)
        # print(row.id)

        all_rows = db.query(MeetingTable).all()  # 전체 행 조회
        print(all_rows)
    finally:
        # pass
        db.close()
