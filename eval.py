import time
from uuid import uuid4

from agent import graph

# (question, expected tool, word the answer should contain)
tests = [
    ("Use a tool to multiply 48 by 37", "multiply", "1776"),
    ("What is 4738 times 9271?", "multiply", "43925998"),
    ("Use a tool to add 245 and 389", "add", "634"),
    ("What is 98765 plus 43219?", "add", "141984"),
    ("Use a tool to divide 144 by 12", "divide", "12"),
    ("According to my notes, what is a checkpointer?", "search_notes", "state"),
    ("According to my notes, what creates the loop?", "search_notes", "edge"),
    ("According to my notes, why do chunks overlap?", "search_notes", "border"),
    ("According to my notes, what does bind_tools do?", "search_notes", "describe"),
    ("Who won IPL 2026?", "web_search", "Bengaluru"),
    ("Search the web: who created Python?", "web_search", "Guido"),
    ("What is the capital of France?", None, "Paris"),
    ("Say hello in one word.", None, "Hello"),
]

tool_correct = 0
answer_correct = 0
completed = 0

for question, expected_tool, keyword in tests:
    config = {"configurable": {"thread_id": str(uuid4())}, "recursion_limit": 10}
    try:
        result = graph.invoke({"messages": [("user", question)]}, config)
    except Exception as e:
        print(f"\nERROR: {question}\n  {e}")
        time.sleep(30)
        continue

    used = [
        call["name"]
        for m in result["messages"]
        for call in getattr(m, "tool_calls", [])
    ]
    answer = result["messages"][-1].content

    tool_ok = (expected_tool in used) if expected_tool else (not used)
    answer_ok = keyword.lower() in answer.replace(",", "").lower()

    completed += 1
    tool_correct += tool_ok
    answer_correct += answer_ok

    print(f"\n{question}")
    print(f"  tools used: {used}")
    print(f"  tool ok: {tool_ok} | answer ok: {answer_ok}")
    if not answer_ok:
        print(f"  answer: {answer[:200]}")

    time.sleep(20)  # pause to stay within the free rate limit

print(f"\nCompleted: {completed}/{len(tests)}")
print(f"Correct tool: {tool_correct}/{completed}")
print(f"Correct answer: {answer_correct}/{completed}")