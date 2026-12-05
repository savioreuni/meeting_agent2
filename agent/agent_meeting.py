from datetime import date
from langchain.agents import create_agent

from db.db_meeting import create_table
from tools.tools_meeting import TOOLS
from llm_config import get_llm


SYSTME_PROMPT = """
    너는 회의록을 정리하는 정리 비서야
    """
