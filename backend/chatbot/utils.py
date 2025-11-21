# chatbot/utils.py (new file for shared helpers)
import json
from typing import Any, Dict

def detect_and_format_tool_call(message_chunk: Any) -> Dict[str, Any] | None:
    """
    Detects tool call from AIMessage.additional_kwargs and formats a UI placeholder.
    Returns dict for easy JSON response, or None if no tool.
    """
    if "tool_calls" in message_chunk.additional_kwargs:
        tool_calls = message_chunk.additional_kwargs["tool_calls"]
        placeholders = []
        
        for tool in tool_calls:
            tool_name = tool["function"]["name"]
            tool_args_str = tool["function"]["arguments"]
            try:
                args_dict = json.loads(tool_args_str)
            except json.JSONDecodeError:
                args_dict = {}
            
            # Customize placeholder based on tool (your logic)
            if tool_name == "fetch_fundamentals":
                company = args_dict.get("company_name", "the company")
                placeholder_text = f"Fetching fundamentals of {company}.."
            elif tool_name == "fetch_technicals":
                company = args_dict.get("company_name", "the company")
                placeholder_text = f"Analyzing technicals for {company}.."
            elif tool_name == "fetch_lstm_forecast":
                company = args_dict.get("company_name", "the company")
                k = args_dict.get("k", 5)
                placeholder_text = f"Forecasting {k}-day prices for {company}.."
            else:
                placeholder_text = f"Fetching data using {tool_name}.."
            
            placeholders.append({
                "tool_name": tool_name,
                "placeholder": placeholder_text,
                "args": args_dict
            })
        
        return {
            "tool_active": True,
            "placeholders": placeholders,
            "total_tools": len(tool_calls)
        }
    
    return None  # No tool call