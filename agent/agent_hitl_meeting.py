import json

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware, SummarizationMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from db.db_meeting import create_table
from tools.tools_meeting import TOOLS
from agent.agent_meeting import TESTS, make_prompt
from llm_config import get_llm

# 어떤 툴을 호출하기 직전에 멈추고 사람에게 물어볼지 정의
INTERRUPT_ON = {
    # save_meeting 호출 시 중단 → 승인 / 인자 수정 후 실행 / 거절 중 선택 가능
    "save_meeting": {"allowed_decisions": ["approve", "edit", "reject"]}
}


def build_agent(checkpointer):
    return create_agent(
        model=get_llm(),
        tools=TOOLS,
        system_prompt=make_prompt(),
        middleware=[  # 에이전트 실행 흐름 중간에 끼어드는 미들웨어들
            HumanInTheLoopMiddleware(
                interrupt_on=INTERRUPT_ON,  # 어떤 툴에서 멈출지
                description_prefix="DB 변경 작업 승인 필요"  # 중단시 보여줄 문구
            ),
            SummarizationMiddleware(  # 이전 메시지를 요약해 컨텍스트 줄임
                model=get_llm(),
                trigger=("tokens", 4000),  # 토큰이 4000 넘으면 요약
                keep=("messages", 10)  # 최근 메시지 10개는 원본 유지
            )
        ],
        # 상태 저장소: interrupt로 멈춘 지점을 기억했다가 Command(resume=...)로 이어서 실행
        checkpointer=checkpointer
    )


def ask_decisions(req: dict):
    print(f"{req["name"]} 승인 필요")

    choice = input("승인(a) / 수정(e) / 거절(r):")
    if choice == "a":
        return {"type": "approve"}
    if choice == "e":
        print("== 수정 ==")
        # return {"type"}
        key = input("수정할 key 입력:")  # title
        value = input(f"{key}내용 입력:")
        req["args"][key] = value

        return {"type": "edit",
                "edited_action": {
                        "name": req["name"],
                        "args": req["args"]
                }
                }
    if choice == "r":
        reason = input("거절 이유 입력:")
        return {"type": "reject", "message": reason}


def run(agent, payload, config):
    result = agent.invoke(payload, config)

    if "__interrupt__" in result:
        req = result["__interrupt__"][0].value["action_requests"]
        decisions = ask_decisions(req[0])
        result = agent.invoke(
            Command(resume={"decisions": [decisions], }), config)
    return result


if __name__ == "__main__":
    create_table()
    agent = build_agent(InMemorySaver())
    config = {"configurable": {"thread_id": "aaa"}}
    for text in TESTS:
        result = run(
            agent, {"messages": [{"role": "user", "content": TESTS[0]}]}, config)
        print("AI:", result["messages"][-1].content)
