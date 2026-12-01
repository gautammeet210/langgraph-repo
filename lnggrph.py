from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from tools import websearch_tool, analyze_document, data_analyzer
from llm_model import ask_llm

class State(TypedDict):
    question: str
    file_path: str
    answer: str

    
def web_node(state: State):
    return {"answer": websearch_tool(state["question"])}
def document_node(state: State):
    return {"answer":analyze_document(state["file_path"])}

def data_node(state: State):
    summary = data_analyzer(state["file_path"])
    answer = ask_llm(f"""You are an expert data analyst. The user asked: {state['question']}

Analyze the data below and answer with exact numbers, real insights and recommendations.
Do not write code. Do not use placeholders.

Data:
{summary[:5000]}""")
    return {"answer": answer}

def router(state: State):
    path = state["file_path"].lower()
    if not path:
        return "web"
    if path.endswith((".csv", ".xlsx", ".xls", ".sql")):
        return "data"
    return "document"

builder = StateGraph(State)
builder.add_node("document", document_node)
builder.add_node("data", data_node)
builder.add_node("web", web_node)
builder.add_conditional_edges(START, router)
for name in ("document", "data", "web"):
    builder.add_edge(name, END)
graph = builder.compile()

if __name__ == "__main__":
    while True:
        question = input("Ask something: ")
        if question.lower() in ("exit", "quit"):
            break
        file_path = input("File path (Enter if none): ").strip().strip('"')
        result = graph.invoke({"question": question, "file_path": file_path, "answer": ""})
        print("\n", result["answer"], "\n")