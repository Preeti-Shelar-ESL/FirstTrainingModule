from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str | None = Field(default=None, env="OPENAI_API_KEY")
    tavily_api_key: str | None = Field(default=None, env="TAVILY_API_KEY")
    data_dir: Path = Field(default_factory=lambda: Path("data"), env="DATA_DIR")
    vector_db_dir: Path = Field(default_factory=lambda: Path("vector_db"), env="VECTOR_DB_DIR")
    embedding_model: str = Field(default="text-embedding-3-small")
    llm_model: str = Field(default="gpt-5-mini")

    class Config:
        env_file = str(Path(__file__).resolve().parents[1] / ".env")
        env_file_encoding = "utf-8"

    @property
    def db_path(self) -> Path:
        return self.data_dir / "meridian_wealth.db"

    @property
    def policy_documents_dir(self) -> Path:
        return self.data_dir / "policy_documents"

    @property
    def policy_index_dir(self) -> Path:
        return self.vector_db_dir / "policy_retriever"
 