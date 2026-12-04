# 전체 순서 (2~6단계 혼자 진행용 지도)

원본 폴더 `ex07-quiz`의 파일과 우리 파일은 이렇게 짝지어져요.

| 단계 | 내가 만들 파일 | 참고할 원본 | 확인 명령 |
| :--- | :--- | :--- | :--- |
| 1 ✅ | `llm_config.py` | `llm_config.py` | `python llm_config.py` |
| 2 | `db.py` | `db_test.py` | `python db.py` |
| 3 | `schemas.py` | `schemas_test.py` (앞부분만) | `python schemas.py` |
| 4 | `tools.py` | `tools_test.py` | `python tools.py` |
| 5 | `agent.py` | `agent_test.py` | `python agent.py` |
| 6 | `agent_hitl.py` | `agent_hitl_test.py` | `python agent_hitl.py` |

**규칙:** 파일은 항상 아래 파일만 import해요 (`db → schemas → tools → agent → agent_hitl`). 그래서 앞 단계 실행이 성공해야 다음 단계로 넘어가세요.

## 2단계 `db.py`: 엑셀 시트(테이블) 만들기

### 만들기 전에 할 일

MySQL을 켜고, 사용할 DB가 실제로 있는지 확인하세요.

원본은 `root:mysql@localhost:3306/fastapi`를 쓰고 있어요. 비밀번호를 원본처럼 코드에 직접 쓰는 대신 `.env`에 `DATABASE_URL=...`로 넣고 `os.getenv`로 꺼내 쓰면 1단계에서 배운 걸 복습할 수 있어요.

### 쓰는 순서

1. `import` (`sqlalchemy`, `datetime`)
2. `DATABASE_URL`과 `engine` 만들기
3. `class Base(DeclarativeBase)`
4. `class MinutesTable(Base)`: 컬럼 8개
5. `SessionLocal = sessionmaker(...)`
6. `def create_table()`
7. `if __name__ == "__main__":` 아래에 연습 코드 작성
   - 저장
   - 전체 조회
   - id로 조회
   - 수정
   - JSON 수정
   - 삭제

### 원본과 다르게 할 것 ⚠️

- 원본 클래스 이름은 `Minutes`예요. 3단계 Pydantic 클래스 이름도 `Minutes`라서 헷갈리니까 처음부터 **`MinutesTable`**로 지으세요. 그러면 별칭 줄(`MinutesTable = Minutes`)도 필요 없어요.
- 원본에는 `except: pass`가 있어요. 이러면 에러가 나도 아무것도 안 보여서 공부할 때 최악이에요. `except Exception as e: db.rollback(); print("에러:", e)`로 바꾸세요.
- 원본은 `db.add` / `commit` / `refresh`가 주석 처리돼 있어요. 주석을 풀어야 실제로 저장돼요.
- 연습 코드를 한 번에 다 치지 말고 `저장만 → 실행 → 조회 추가 → 실행`처럼 조금씩 늘려 가세요.

### 성공 확인

- 콘솔에 `['minutes']`가 나오고, 저장 후 `id`가 `None`에서 숫자로 바뀌면 성공이에요.
- MySQL Workbench에서 `SELECT * FROM minutes;`로 직접 확인해도 좋아요.

## 3단계 `schemas.py`: AI가 채울 "빈 양식" 만들기

### 쓰는 순서

`ActionItem → Minutes → MinutesRead` 순서로 작성하세요. `ActionItemUpdate`는 선택이에요.

### 원본과 다르게 할 것 ⚠️

- 원본 `schemas_test.py`에는 DB 저장·수정·삭제 함수까지 섞여 있어요. 우리 `schemas.py`는 **양식(클래스)만** 두세요. 저장 함수는 4단계 `tools.py`에서 써요.
- `Field(description=...)`은 AI가 읽는 작성 안내문이에요. 대충 쓰지 말고 구체적으로 쓰세요. 결과 품질이 여기서 갈려요.
- 테스트는 `__main__` 아래에서 하세요. `Minutes(...)` 객체를 만들어 `print(x.model_dump(mode="json"))`로 날짜가 문자열로 바뀌는지만 보면 돼요.

### 성공 확인

일부러 `meeting_date="아무거나"`를 넣어 보세요. `ValidationError`가 나면 양식 검사가 잘 동작하는 것이에요.

## 4단계 `tools.py`: AI가 누를 수 있는 "버튼" 만들기

### 쓰는 순서

1. `add_minutes(minutes, db)`: 일반 함수 (Pydantic → dict → `MinutesTable` → 저장)
2. `@tool(args_schema=Minutes) save_minutes(**kwargs)`
3. `get_minutes_one(minutes_id, db)`: 일반 함수
4. `@tool get_minutes(minutes_id: int)`
5. `TOOLS = [save_minutes, get_minutes]`

### 원본과 다르게 할 것 ⚠️

- `import`를 `db_test`, `schemas_test`에서 **`db`, `schemas`**로 바꾸세요.
- 툴 함수 바로 아래의 `"""설명"""`(docstring)은 AI가 이 버튼이 뭔지 알아보는 이름표예요. 지우면 안 돼요.
- 테스트할 때는 `save_minutes.invoke({...})`처럼 dict를 넘기세요. 원본처럼 Pydantic 객체를 넘기면 버전에 따라 에러가 날 수 있어요.
- `TOOLS = [...]`는 `if __name__` 위에 두는 게 깔끔해요.

### 성공 확인

`저장완료 (id=N)`가 나오고, 이어서 `get_minutes.invoke({"minutes_id": N})`이 JSON을 돌려주면 성공이에요.

## 5단계 `agent.py`: 버튼을 스스로 누르는 비서 만들기

### 쓰는 순서

1. `SYSTEM_PROMPT`
2. `make_prompt()` (오늘 날짜 넣기)
3. `agent = create_agent(...)`
4. `SAMPLES`
5. `__main__`

### 원본과 다르게 할 것 ⚠️

- 원본 프롬프트에는 없는 툴(`search_minutes`, `update_action_item`)이 적혀 있어요. 그 두 줄을 지우세요. 안 그러면 AI가 없는 버튼을 찾으려 해요.
- `get_llm(max_tokens=2048)`처럼 길이를 늘려 주세요. 회의록이 길면 512에서 잘릴 수 있어요.
- 먼저 `SAMPLES[0]`(저장)을 돌리고, 나온 id로 `"N번 회의록 보여줘"`(조회)를 돌려 보세요.

### 성공 확인

메시지 흐름이 `human → ai(툴 호출) → tool(저장완료) → ai(최종 답변)` 순서로 출력되고, `'금요일까지'`가 실제 날짜로 바뀌어 저장되면 성공이에요.

## 6단계 `agent_hitl.py`: 저장 전에 "결재받는" 비서 만들기

### 쓰는 순서

1. `INTERRUPT_ON`
2. `build_agent(checkpointer)` (미들웨어 2개)
3. `ask_decision(req)`
4. `run(agent, payload, config)`
5. `__main__`

### 원본과 다르게 할 것 ⚠️

- `from agent_test import ...`를 **`from agent import ...`**로 바꾸세요.
- `run()`의 `if "__interrupt__" in result:`를 **`while`**로 바꾸세요. 거절한 뒤 AI가 다시 저장을 시도하면 또 멈춰야 하거든요.
- `ask_decision`에서 `a/e/r`이 아닌 글자를 치면 `None`이 반환돼 에러가 나요. 다시 입력받도록 반복문으로 감싸세요.
- 수정(`e`)할 때 `title`이나 `summary` 같은 글자 필드만 테스트하세요. `attendees`처럼 목록인 필드에 글자를 넣으면 양식 검사에서 걸려요.

### 성공 확인

아래 세 가지를 각각 해 보세요.

- **a (승인):** DB에 저장돼요.
- **e (수정):** 고친 값으로 저장돼요.
- **r (거절):** 저장되지 않고 AI가 이유를 반영해 다시 물어봐요.

## 막혔을 때 혼자 푸는 순서

1. 에러 메시지 맨 아래 줄을 먼저 읽기 (진짜 원인은 보통 거기 있어요)
2. 그 위에 나오는 내 파일 이름과 줄 번호 찾기
3. 의심 가는 변수를 `print(type(x), x)`로 찍어 보기
4. 원본과 내 코드를 한 줄씩 비교하기 (import 이름, 오타, 들여쓰기)

그래도 안 풀리면 에러 전문을 가져와 주세요. 원인만 짚어 드릴게요.
