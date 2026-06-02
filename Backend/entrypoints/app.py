from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.agents import FinancialAgentService
from src.config import Settings
from src.schemas import AgentInfoResponse, AgentResponse, QueryRequest

ROOT_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = ROOT_DIR / "frontend"
STATIC_DIR = FRONTEND_DIR / "static"
TEMPLATES_DIR = FRONTEND_DIR / "templates"

settings = Settings()
app = FastAPI(
    title="Model6.4Agent Financial Analyst Agent",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

agent_service: FinancialAgentService | None = None


@app.on_event("startup")
def startup_event() -> None:
    global agent_service
    agent_service = FinancialAgentService(settings)


@app.get("/", response_class=HTMLResponse)
def home(request: Request) -> HTMLResponse:
    template = templates.get_template("index.html")
    return HTMLResponse(template.render({"request": request}))


@app.get("/health")
def health_check() -> dict[str, object]:
    return {
        "status": "ok",
        "model": "Model6.4Agent",
        "ready": agent_service is not None and agent_service.agent is not None,
    }


@app.get("/agentinfo", response_model=AgentInfoResponse)
def agent_info() -> AgentInfoResponse:
    if agent_service is None:
        raise HTTPException(status_code=503, detail="agent is not initialized")

    return AgentInfoResponse(**agent_service.get_agent_metadata())


@app.get("/chat", response_class=HTMLResponse)
def chat(request: Request) -> HTMLResponse:
    template = templates.get_template("chat.html")
    return HTMLResponse(template.render({"request": request}))


@app.post("/query", response_model=AgentResponse)
def query_agent(request: QueryRequest) -> AgentResponse:
    if not request.prompt or not request.prompt.strip():
        raise HTTPException(status_code=400, detail="prompt must not be empty")

    if agent_service is None:
        raise HTTPException(status_code=503, detail="agent is not initialized")

    if agent_service.agent is None:
        try:
            agent_service.load()
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc))

    answer, tools_used = agent_service.run(request.prompt)
    return AgentResponse(query=request.prompt, answer=answer, tools_used=tools_used)
 