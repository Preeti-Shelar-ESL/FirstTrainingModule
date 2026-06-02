from pydantic import BaseModel
from typing import List


class QueryRequest(BaseModel):
    prompt: str
    client_id: str | None = None
    use_web_search: bool = True


class AgentResponse(BaseModel):
    query: str
    answer: str
    tools_used: List[str] = []


class AgentInfoResponse(BaseModel):
    status: str
    agent_loaded: bool
    ready: bool
    system_prompt: str
    llm_model: str
    embedding_model: str
    tools: List[str] = []
 