from pydantic import BaseModel, Field, ConfigDict
from datetime import date, datetime
from db.db_meeting import SessionLocal, MeetingTable, create_table


class ActionItem(BaseModel):
    owner: str = Field(description="담당자 이름, 없으면 *미정*")
    task: str = Field(description="해야하는 일")
    due: date | None = Field(None, description="마감일 YYYY-MM-DD,없으면 null")


class Meeting(BaseModel):
    title: str = Field(description="회의 종류 예) 주간회의")
    meeting_date: date = Field(description="회의 날짜 YYYY-MM-DD 날짜를 모르겠다면 *오늘*")
    attendees: list[str] = Field(description="참석자 이름 목록 전원이면 ['전원']")
    summary: str = Field(description="회의 내용 간단한 한문장 요약")
    decisions: list[str] = Field(description="확정된 결정 사항 목록")
    action_items: list[ActionItem] = Field(description="담당자별 할 일 목록")


class MeetingRead(Meeting):  # Meeting 상속 + db가 만든 값 조회용
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)  # dict 대신 orm 속성에서 값 읽기 허용


if __name__ == "__main__":
    test = Meeting(
        title="주간회의",
        meeting_date="2026-12-12",
        attendees=["강아지", "고양이"],
        summary="간식 메뉴 결정",
        decisions=["츄르 확정"],
        action_items=[{"owner": "고양이", "task": "츄르 쇼핑", "due": "2026-12-05"}],
    )
    create_table()
    db = SessionLocal()

    try:
        data = test.model_dump()  # pydantic 객체를 dict로 변환
        items = []
        for item in test.action_items:
            # json은 날짜를 저장 못 해서 날짜-> 글자
            items.append(item.model_dump(mode="json"))
        data["action_items"] = items

        row = MeetingTable(**data)  # ** dict를 이름=값 형태로 풀어서 넘
        print(row.id)
        db.add(row)
        db.commit()
        db.refresh(row)
        print(row.id)

    finally:
        db.close()
