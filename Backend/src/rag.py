from pathlib import Path
from typing import Iterable

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

from .config import Settings


def _load_policy_documents(policy_dir: Path) -> list[Document]:
    pdf_files = sorted(policy_dir.glob("*.pdf"))
    text_files = sorted(policy_dir.glob("*.txt"))
    files = pdf_files + text_files
    if not files:
        raise FileNotFoundError(f"No policy documents found in {policy_dir}")

    documents: list[Document] = []
    for doc_path in files:
        if doc_path.suffix.lower() == ".pdf":
            loader = PyPDFLoader(str(doc_path))
            documents.extend(loader.load())
        else:
            loader = TextLoader(str(doc_path), encoding="utf-8")
            documents.extend(loader.load())
    return documents


def _split_documents(documents: Iterable[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=250,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(list(documents))


def build_policy_retriever(settings: Settings, embeddings: OpenAIEmbeddings):
    policy_dir = settings.policy_documents_dir
    documents = _load_policy_documents(policy_dir)
    chunks = _split_documents(documents)
    retriever = FAISS.from_documents(chunks, embeddings)
    settings.policy_index_dir.mkdir(parents=True, exist_ok=True)
    retriever.save_local(str(settings.policy_index_dir))
    return retriever.as_retriever(search_kwargs={"k": 4})


def get_policy_retriever(settings: Settings, embeddings: OpenAIEmbeddings):
    if settings.policy_index_dir.exists():
        try:
            return FAISS.load_local(str(settings.policy_index_dir), embeddings).as_retriever(search_kwargs={"k": 4})
        except Exception:
            pass
    return build_policy_retriever(settings, embeddings)
 