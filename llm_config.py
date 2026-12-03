import os
from langchain_aws import ChatBedrockConverse
from dotenv import load_dotenv
load_dotenv()


def get_llm(model: str = "BEDROCK_MODEL_ID", max_token: int = 512, temperature: float = 0.3):
    return ChatBedrockConverse(
        model=os.getenv(model),
        region_name=os.getenv("AWS_DEFAULT_REGION"),
        max_tokens=max_token,  # 답변 최대 길이
        temperature=temperature  # 낮을수록 같은 답
    )


if __name__ == "__main__":
    llm = get_llm()
    res = llm.invoke("힘들어")
    print(res)
