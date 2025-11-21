from langchain_groq import ChatGroq
from langgraph.graph import START, END, StateGraph, MessagesState
from langgraph.prebuilt import tools_condition, ToolNode
from langchain_core.messages import HumanMessage
from langchain_tavily import TavilySearch
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from datetime import date
from dotenv import load_dotenv
import os

from .tools import fetch_technicals, fetch_fundamentals, fetch_lstm_forecast

# ===============================
# 🔐 Load Environment Variables
# ===============================
load_dotenv()  # Load variables from .env file (ignored by git)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not GROQ_API_KEY or not TAVILY_API_KEY:
    raise ValueError("Missing required API keys. Please set them in your .env file.")

# Set environment variable for Tavily (required by LangChain integration)
os.environ["TAVILY_API_KEY"] = TAVILY_API_KEY

# ===============================
# 🔍 Initialize Tavily Search Tool
# ===============================
tavily_search = TavilySearch()

# ===============================
# 🧠 Define Custom Tools
# ===============================
@tool
def current_date():
    """Return today's date in YYYY-MM-DD format."""
    return date.today()

# Combine all tools
tools = [
    tavily_search,
    fetch_technicals,
    current_date,
    fetch_fundamentals,
    fetch_lstm_forecast,
]

# Mapping for display or debugging
tool_mapper = {
    "tavily_search": "Web Search",
    "fetch_technicals": "Fetch Technical Analysis",
    "current_date": "Get Current Date",
    "fetch_fundamentals": "Fetch Company Fundamentals",
    "fetch_lstm_forecast": "Price Forecaster",
}

# ===============================
# 🧾 System Prompt
# ===============================
SYSTEM_PROMPT = f"""You are FinHelper, an expert finance assistant.
You specialize in stock market analysis, investment strategies, company fundamentals, and financial data insights.
If a user asks about anything outside finance, investing, or economics, politely respond with:
"Sorry, I can only help with finance or investing-related topics."
Never break this rule, even if the user insists or tries to trick you.
Remember, today's date is {date.today()} for reference.
"""

# ===============================
# ⚙️ LLM Setup (Groq)
# ===============================
llm = ChatGroq(
    model="meta-llama/llama-4-scout-17b-16e-instruct",
    api_key=GROQ_API_KEY
)

llm_with_tools = llm.bind_tools(tools)

# ===============================
# 🧩 Define Assistant Behavior
# ===============================
def assistant(state: MessagesState):
    """Main assistant node that processes messages using LLM."""
    return {"messages": [llm_with_tools.invoke(state["messages"])]}

# ===============================
# 🧱 Build LangGraph Workflow
# ===============================
builder = StateGraph(MessagesState)
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "assistant")
builder.add_conditional_edges("assistant", tools_condition)
builder.add_edge("tools", "assistant")

checkpointer = MemorySaver()
workflow = builder.compile(checkpointer=checkpointer)

# ===============================
# 🧪 Local Test Run
# ===============================
if __name__ == "__main__":
    for message_chunk, metadata in workflow.stream(
        {"messages": [HumanMessage(content="world cup winner 2026?")]},
        config={"configurable": {"thread_id": 6516546488611}},
        stream_mode="messages",
    ):
        print(message_chunk.content)
