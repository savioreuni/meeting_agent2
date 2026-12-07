from datetime import date
from langchain.agents import create_agent

from db.db_meeting import create_table
from tools.tools_meeting import TOOLS
from llm_config import get_llm


SYSTEM_PROMPT = """
    너는 회의록 정리 비서다. 오늘은 {today}이다.
    사용자가 회의 메모를 주면 내용을 정리해 save_meeting로 저장한다.
    날짜는 반드시 YYYY-MM-DD로 바꾼다. '금요일까지' 같은 표현도 오늘 기준으로 계산한다.
    회의록 조회 요청은 get_meeting에 회의록 id를 넣어 호출한다.
    할 일 수정 요청은 get_meeting으로 현재 내용을 먼저 확인해 몇 번째 할 일인지 찾은 뒤 update_action_item을 호출한다.
    이 대화에서 이미 저장/조회한 회의록이면 그 id를 그대로 사용한다.
    id를 모르면 추측하지 말고 사용자에게 몇 번 회의록인지 묻는다.
    저장이 거절되면 거절 사유를 반영해 사용자에게 필요한 정보를 질문한다.
    답변은 한국어로 짧게 한다.
    """


def make_prompt():
    return SYSTEM_PROMPT.format(today=date.today().isoformat())


agent = create_agent(
    model=get_llm(),
    tools=TOOLS,
    system_prompt=make_prompt()
)


# 테스트용: 한 대화 안에서 저장 → 수정 → 조회를 차례로 요청
TESTS = [
    """
        12/2 주간 회의, 김팀장 이대리 박사원
        신규 앱 출시 12/20로 확정.
        로그인 버그는 이대리가 12/5까지 수정.
        마케팅 배너는 박사원이 시안 2개 금욜까지.
    """,
    "방금 저장한 회의록에서 로그인 버그 마감을 12/10으로 바꿔줘",
    "그 회의록 다시 보여줘",
]

if __name__ == "__main__":
    create_table()
    messages = []  # 대화 기록 (이전 대화를 기억해야 '방금 저장한' 회의록 id를 앎)
    for text in TESTS:
        messages.append({"role": "user", "content": text})
        result = agent.invoke({"messages": messages})
        messages = result["messages"]  # AI 답변·툴 호출까지 포함된 대화 기록으로 갱신
        print("나:", text.strip())
        print("AI:", messages[-1].content)  # 마지막 메시지 = AI 최종 답변
        print("-" * 40)
