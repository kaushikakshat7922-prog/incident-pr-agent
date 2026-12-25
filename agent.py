from mcp_server import apply_fix, read_repo_file, run_pytest
from typing import TypedDict
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END
from langgraph.types import interrupt

from mcp_server import read_repo_file, run_pytest
from schemas import ProposedFix

class AgentState(TypedDict):
    test_output: str
    target_file: str
    original_code: str
    proposed_fix: dict | None
    status: str

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0)
structured_llm = llm.with_structured_output(ProposedFix)

def inspect_node(state: AgentState) -> dict:
    """Runs pytest and reads the broken file using our MCP tools."""
    test_output = run_pytest()
    code = read_repo_file(state["target_file"])
    return {"test_output": test_output, "original_code": code}

def diagnose_and_propose_node(state: AgentState) -> dict:
    """Asks Gemini for a structured fix."""
    prompt = f"""
You are an AI debugging engineer. A pytest run failed.

Pytest output:
{state['test_output']}

File ({state['target_file']}):
{state['original_code']}

Diagnose the root cause and return the complete corrected file code.
"""
    fix: ProposedFix = structured_llm.invoke(prompt)
    return {"proposed_fix": fix.model_dump()}

def approval_gate_node(state: AgentState) -> dict:
    """Pauses execution and waits for a human to approve or reject."""
    decision = interrupt({
        "message": "Approve applying this fix?",
        "proposed_fix": state["proposed_fix"],
    })
    if decision.get("approved"):
        fix = state["proposed_fix"]
        apply_fix(state["target_file"], fix["fixed_code"])
        verify_output = run_pytest()
        return {"status": "approved_and_applied", "test_output": verify_output}
    return {"status": "rejected"}

builder = StateGraph(AgentState)
builder.add_node("inspect", inspect_node)
builder.add_node("propose", diagnose_and_propose_node)
builder.add_node("approval_gate", approval_gate_node)

builder.set_entry_point("inspect")
builder.add_edge("inspect", "propose")
builder.add_edge("propose", "approval_gate")
builder.add_edge("approval_gate", END)

checkpointer = MemorySaver()
graph = builder.compile(checkpointer=checkpointer)