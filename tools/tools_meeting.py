from datetime import date
from langchain.tools import tool
from sqlalchemy.orm import Session

from db.db_meeting import MeetingTable, SessionLocal
from schemas.schemas_meeting import Meeting, MeetingRead

# Session -> 아무 것도 저장 안된 빈 값
# SessionLocal = db_meeting.py 내 db에 저장해놓은 값


def add_meeting(meeting: Meeting, db: Session):
    data = meeting.model_dump(mode="json")  # pydantic 형식을 json
    # print(data)
    meetingTable = MeetingTable(**data)  # 한줄로 만들기
    db.add(meetingTable)  # DB 장바구니에 담기
    db.commit()  # 진짜로 DB에 저장 확정
    db.refresh(meetingTable)  # DB가 붙여준 id, created_at 받아오기
    # print(data.id)
    # DB에서 나온 행 -> id까지 담긴 Pydantic 변경
    return MeetingRead.model_validate(meetingTable)


@tool(args_schema=Meeting)  # AI => Meeting 양식 전달
def save_meeting(**meeting):  # AI가 칸마다 보낸 값을 meeting 가방(dict) 하나에 담아 받음
    """ 회의 메모를 정리한 회의록 DB에 새로 저장 """  # AI가 읽는 버튼 이름표
    # print(meeting)
    with SessionLocal() as db:  # DB 문 열기 (블록 끝나면 자동으로 닫힘)
        # 가방 -> Meeting 양식으로 만들어 저장 일꾼에게 전달
        result = add_meeting(Meeting.model_validate(meeting), db)
    return result

# ======== TODO : ID로 꺼내기, 조회하기 ===============


if __name__ == "__main__":
    data = {"title": "주간회의",
            "meeting_date": "2026-12-12",
            "attendees": ["강아지", "고양이"],
            "summary": "간식 메뉴 결정",
            "decisions": ["츄르 확정"],
            "action_items": [{"owner": "고양이", "task": "츄르 쇼핑", "due": "2026-12-05"}], }

    result = save_meeting.invoke(data)
    print("??", result)

TOOLS = [save_meeting]
