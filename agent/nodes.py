from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.prebuilt import create_react_agent
from typing import Literal
import logging

from agent.state import AgentState
from agent.tools import read_document, list_documents

logger = logging.getLogger(__name__)

# Initialize LLM
llm = ChatOllama(model="qwen3:8b", temperature=0)

# --- Supervisor ---
# The supervisor decides which agent should act next.
members = ["Evaluator", "Reporter"]
system_prompt = (
    "You are a supervisor managing a documentation evaluation workflow.\n"
    "Your goal is to complete the following sequence:\n"
    "1. Ask the 'Evaluator' to analyze the documents against requirements.\n"
    "2. Once the 'Evaluator' has provided the analysis, ask the 'Reporter' to write the final report. Remind the 'Reporter' that they are only responsible for writing the report, not for analysis or changes.\n"
    "3. Once the 'Reporter' has written the report, respond with FINISH.\n\n"
    "Do not ask the same worker to act twice in a row if they just finished their task.\n"
    "Current workers: {members}."
)

options = ["FINISH"] + members

def supervisor_node(state: AgentState):
    logger.info("[Agent Step] Supervisor started")
    messages = [
        SystemMessage(content=system_prompt.format(members=", ".join(members))),
    ] + state["messages"]
    
    logger.info(f"[LLM Invocation] Supervisor input messages count: {len(messages)}")
    response = llm.invoke(messages + [
        HumanMessage(content=f"Who should act next? Options: {options}")
    ])
    logger.info(f"[LLM Response] Supervisor output: {response.content}")
    
    content = response.content.strip()
    # Simple logic to prevent looping if the LLM is stubborn
    last_message = state["messages"][-1]
    if last_message.name == "Reporter":
        return {"next": "FINISH"}
    if last_message.name == "Evaluator" and "Evaluator" in content:
        # Force move to Reporter if Evaluator just finished
        return {"next": "Reporter"}
    
    if "Evaluator" in content:
        # we are logging that the next step is the Evaluator, and include in the log the entire message the Evaluator receives
        logger.info(f"[LLM Invocation] Evaluator input messages count: {len(messages)}")
        logger.info(f"[LLM Invocation] Evaluator input messages: {messages}")
        return {"next": "Evaluator"}
    elif "Reporter" in content:
        return {"next": "Reporter"}
    else:
        return {"next": "FINISH"}

# --- Evaluator ---
# Uses tools to inspect files and compare against requirements.
evaluator_agent = create_react_agent(llm, tools=[read_document, list_documents])

def evaluator_node(state: AgentState):
    logger.info("[Agent Step] Evaluator started")
    logger.info(f"[LLM Invocation] Evaluator input messages count: {len(state['messages'])}")
    logger.info(f"[LLM Invocation] Evaluator input messages: {state['messages']}")
    # Perform the evaluation based on the requirements
    res = evaluator_agent.invoke(state)
    output_content = res["messages"][-1].content
    logger.info(f"[LLM Response] Evaluator output: {output_content}")
    logger.info(f"[Agent Result] Evaluator output length: {len(output_content)} chars")
    return {
        "messages": [
            HumanMessage(content=output_content, name="Evaluator")
        ]
    }

# --- Reporter ---
# Synthesizes the findings.
reporter_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a technical writer. You will write a final report based on the analysis provided by the Evaluator."),
    MessagesPlaceholder(variable_name="messages"),
    ("system", "Generate a consolidated markdown report verifying if the documents meet the following requirements:\n\n{requirements}")
])

def reporter_node(state: AgentState):
    logger.info("[Agent Step] Reporter started")
    chain = reporter_prompt | llm
    response = chain.invoke(state)
    logger.info(f"[LLM Response] Reporter output length: {len(response.content)} chars")
    return {
        "messages": [
            HumanMessage(content=response.content, name="Reporter")
        ]
    }
