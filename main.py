from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from langgraph.types import Command
import uvicorn
# from agent.agent_meeting import agent
from langgraph.checkpoint.memory import InMemorySaver
from agent.agent_hitl_meeting import build_agent, run
app = FastAPI()


agent = build_agent(InMemorySaver())


@app.get("/chat")
def send_text(text: str, u_id: str):
    config = {"configurable": {"thread_id": u_id}}
    result = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": text
            }
        ]},
        config
    )
    # confirm_text(result["messages"][-1].content)
    return result["messages"][-1].content


@app.get("/confirm")
def confirm_text(u_id: str, choice: str, reject: str | None = None, key: str | None = None, value: str | None = None):
    config = {"configurable": {"thread_id": u_id}}
    if choice == "승인":
        decisions = {"type": "approve"}
    if choice == "수정":
        req = agent.get_state(config).interrupts[0].value["action_requests"][0]
        req["args"][key] = value
        decisions = {
            "type": "edit",
            "edited_action": {
                "name": req["name"],
                "args": req["args"]
            }
        }
    if choice == "거절":
        decisions = {"type": "reject", "message": reject}
    result = agent.invoke(
        Command(resume={"decisions": [decisions]}), config
    )
    return result["messages"][-1].content


@app.get("/")
def index():
    return FileResponse(Path(__file__).parent / "index.html")


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
