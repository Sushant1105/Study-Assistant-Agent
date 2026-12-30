from langgraph.graph import StateGraph,MessagesState,START,END
from langgraph.prebuilt import ToolNode,tools_condition
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from datetime import date
from langchain_core.messages import SystemMessage
from ddgs import DDGS
# from langgraph.checkpoint.memory import InMemorySaver
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from langchain_core.messages import trim_messages
from uuid import uuid4
from langgraph.errors import GraphRecursionError
from rag_tool import search_notes

load_dotenv()

@tool
def multiply(a:int ,b:int)->int:
    """Multiply two integers."""
    return a*b

@tool
def add(a:int,b:int)->int:
    """add two intergers."""
    return a+b

@tool
def divide(a: float, b: float) -> float:
    """Divide a by b."""
    return a / b

@tool
def web_search(query:str)->str:
    """Search the web for current or recent information"""
    try:
        results=DDGS().text(query,max_results=3)
    except Exception as e:
        return f"Search failed: {e}"
    return "\n\n".join(
        f"{r['title']}\n{r['href']}\n{r['body']}" for r in results
    )


tools=[multiply,add,divide,web_search,search_notes]
llm=ChatGroq(model="openai/gpt-oss-20b",temperature=0)
llm_with_tools=llm.bind_tools(tools)

def agent(state: MessagesState):
    system = SystemMessage(
        f"Today's date is {date.today()}. "
        "You can search the web with the web_search tool. "
        "For recent events or anything you are unsure about, "
        "search first instead of refusing. Answer from the search results."
        "Search at most twice for one question. If you still cannot find it, say so. "
        "Do not add citation markers. When you use web results, give the source link in plain text."
    )
    recent = trim_messages(
    state["messages"], max_tokens=12, token_counter=len,
    strategy="last", start_on="human",
    )
    response = llm_with_tools.invoke([system] + recent)
    return {"messages": [response]}

builder=StateGraph(MessagesState)
builder.add_node("agent",agent)
builder.add_node("tools",ToolNode(tools,handle_tool_errors=True))
builder.add_edge(START,"agent")
builder.add_conditional_edges("agent",tools_condition)
builder.add_edge("tools",'agent')
conn=sqlite3.connect("memory.db",check_same_thread=False)
graph=builder.compile(checkpointer=SqliteSaver(conn))


def new_config():
    return {"configurable": {"thread_id": str(uuid4())}, "recursion_limit": 10}

if __name__ == "__main__":
    config = new_config()

    while True:
        question = input("\nYou: ")
        if question.lower() == "exit":
            break
        try:
            result = graph.invoke({"messages": [("user", question)]}, config)

            messages = result["messages"]
            last_question = max(i for i, m in enumerate(messages) if m.type == "human")
            for m in messages[last_question:]:
                for call in getattr(m, "tool_calls", []):
                    print("Used:", call["name"], call["args"])

            print("Agent:", messages[-1].content)
        except GraphRecursionError:
            print("Agent: Too many steps. Starting a new chat.")
            config = new_config()
        except Exception as e:
            print(f"Error: {e}")
            config = new_config()