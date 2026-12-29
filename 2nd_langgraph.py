from langgraph.graph import StateGraph,MessagesState,START,END
from langgraph.prebuilt import ToolNode,tools_condition
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage

load_dotenv()

@tool
def multiply(a:int ,b:int)->int:
    """Multiply two integers."""
    return a*b

@tool
def add(a:int,b:int)->int:
    """add two intergers."""
    return a+b

tools={"multiply":multiply,"add":add}
llm=ChatGroq(model="openai/gpt-oss-20b",temperature=0)
llm_with_tools=llm.bind_tools([multiply,add])

def agent(state:MessagesState):
    return {"messages":[llm_with_tools.invoke(state["messages"])]}

builder=StateGraph(MessagesState)
builder.add_node("agent",agent)
builder.add_node("tools",ToolNode([add,multiply]))
builder.add_edge(START,"agent")
builder.add_conditional_edges("agent",tools_condition)
builder.add_edge("tools",'agent')
builder.add_edge("tools","agent")
graph=builder.compile()


result = graph.invoke(
    {"messages": [("user", "What is 12 plus 30, then multiplied by 7?")]},
    {"recursion_limit": 10},
)
for m in result["messages"]:
    m.pretty_print()
