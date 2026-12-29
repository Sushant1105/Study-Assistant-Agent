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


messages=[HumanMessage("add 12 to 30, then multiplied by 7?")]

for step in range(5):
    response=llm_with_tools.invoke(messages)
    messages.append(response)

    if not response.tool_calls:
        print("Final",response.content)
        break

    for call in response.tool_calls:
        result=tools[call["name"]].invoke(call)
        print("Ran",call["name"],call["args"],"->",result.content)
        messages.append(result)
else:
    print("Stopped:step limit reached")


# response=llm_with_tools.invoke("What is 12 plus 30, then multiplied by 7?")
# print("Text:",response.content)
# print("Tools calls:",response.tool_calls)
