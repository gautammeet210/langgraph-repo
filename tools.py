from llm_model import ask_llm
import pandas as pd
import duckdb
from typing import Optional
from ddgs import DDGS
from langchain_community.document_loaders import PyMuPDFLoader, Docx2txtLoader, TextLoader


def websearch_tool(query: str, max_results: int = 5) -> str:
    """Search the web in very thoroughly depth for current information or any information related to the question and return the results."""
    try:
        results = list(DDGS.text(query, max_results=max_results))
        content = [f"{r['title']}\n{r['body']}\nSource: {r['href']}" for r in results]
        return "\n\n".join(content) or "No results found"
    except Exception as e:
        return f"Search failed: {e}"


def document_loader(file_path: str) -> str:
    """Read a PDF, Word or text file and return its text."""
    path = file_path.lower()
    loader = (PyMuPDFLoader(file_path) if path.endswith(".pdf") else
              Docx2txtLoader(file_path) if path.endswith((".docx", ".doc")) else
              TextLoader(file_path, encoding="utf-8"))
    text = "\n".join(page.page_content for page in loader.load())
    return text[:5000]


def analyze_document(file_path: str) -> str:
    """Analyze a PDF, Word or text document: key points, highlights, risks and takeaways."""
    try:
        text = document_loader(file_path)[:5000]
    except Exception as e:
        return f"Could not read file: {e}"
    if not text.strip():
        return "The file has no readable text."
    return ask_llm(f"Analyze this document and give key points, highlights, risks and takeaways:\n\n{text}")


def data_analyzer(file_path: str, sql: Optional[str] = None) -> str:
    """Analyze a csv, excel or sql file. Without sql: shows tables and statistics. With sql: runs the query and returns exact results."""
    path = file_path.lower()
    try:
        con = duckdb.connect()
        if path.endswith(".csv"):
            con.register("data", pd.read_csv(file_path))
        elif path.endswith((".xlsx", ".xls")):
            for sheet, df in pd.read_excel(file_path, sheet_name=None).items():
                con.register(sheet, df)
        elif path.endswith(".sql"):
            con.execute(open(file_path, encoding="utf-8").read())
        else:
            return "Unsupported file type."

        if sql:
            return con.execute(sql).df().head(50).to_string()[:3000]

        out = ""
        for t in con.execute("SHOW TABLES").df()["name"]:
            sample = con.execute(f'SELECT * FROM "{t}" LIMIT 5').df()
            stats = con.execute(f'SELECT column_name, column_type, min, max, approx_unique, null_percentage FROM (SUMMARIZE "{t}")').df()
            out += f'TABLE "{t}"\n{sample}\n{stats.to_string()}\n\n'
        return out[:3000] if out else "No tables found."
    except Exception as e:
        return f"Error: {e}"