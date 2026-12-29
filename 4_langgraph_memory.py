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
def web_search(query:str)->str:
    """Search the web for current or recent information"""
    try:
        results=DDGS().text(query,max_results=3)
    except Exception as e:
        return f"Search failed: {e}"
    return "\n\n".join(
        f"{r['title']}\n{r['href']}\n{r['body']}" for r in results
    )


tools=[multiply,add,web_search]
llm=ChatGroq(model="openai/gpt-oss-20b",temperature=0)
llm_with_tools=llm.bind_tools(tools)

def agent(state: MessagesState):
    system = SystemMessage(
        f"Today's date is {date.today()}. "
        "You can search the web with the web_search tool. "
        "For recent events or anything you are unsure about, "
        "search first instead of refusing. Answer from the search results."
    )
    response = llm_with_tools.invoke([system] + state["messages"])
    return {"messages": [response]}

builder=StateGraph(MessagesState)
builder.add_node("agent",agent)
builder.add_node("tools",ToolNode(tools))
builder.add_edge(START,"agent")
builder.add_conditional_edges("agent",tools_condition)
builder.add_edge("tools",'agent')
conn=sqlite3.connect("memory.db",check_same_thread=False)
graph=builder.compile(checkpointer=SqliteSaver(conn))


config = {"configurable": {"thread_id": "chat-1"}, "recursion_limit": 10}

while True:
    question = input("\nYou: ")
    if question.lower() == "exit":
        break
    result = graph.invoke({"messages": [("user", question)]}, config)
    print("Agent:", result["messages"][-1].content)