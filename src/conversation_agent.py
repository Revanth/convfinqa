from anthropic import Anthropic
from dotenv import load_dotenv
from src.conversation_context import conversation_context

load_dotenv()
client = Anthropic()
Tools = [
    {
        "name": "add",
        "description": "Add two numbers",
        "input_schema": {
            "type": "object",
            "properties": {
                "a": {"type": "number", "description": "The first number"},
                "b": {"type": "number", "description": "The second number"}
            },
            "required": ["a", "b"],
        },
    },
    {
        "name": "subtract",
        "description": "Subtract two numbers",
        "input_schema": {
            "type": "object",
            "properties": {
                "a": {"type": "number", "description": "The first number"},
                "b": {"type": "number", "description": "The second number"}
            },
            "required": ["a", "b"],
        },
    },
    {
        "name": "multiply",
        "description": "Multiply two numbers or converting higher units to lower units like millions to thousands or millions to dollars",
        "input_schema": {
            "type": "object",
            "properties": {
                "a": {"type": "number", "description": "The first number"},
                "b": {"type": "number", "description": "The second number"}
            },
            "required": ["a", "b"],
        },
    },
    {
        "name": "divide",
        "description": "Divide two numbers or converting lower units to higher units like thousands to millions or thousands to dollars",
        "input_schema": {
            "type": "object",
            "properties": {
                "a": {"type": "number", "description": "The first number"},
                "b": {"type": "number", "description": "The second number"}
            },
            "required": ["a", "b"],
        },
    }
]

def execute_tool(tool_name, tool_input):
    if tool_name == "add":
        result = tool_input["a"] + tool_input["b"]
    elif tool_name == "subtract":
        result = tool_input["a"] - tool_input["b"]
    elif tool_name == "multiply":
        result = tool_input["a"] * tool_input["b"]
    elif tool_name == "divide":
        if tool_input["b"] == 0:
            return {"error": "Division by zero is not allowed"}
        result = round(tool_input["a"] / tool_input["b"], 5)
    else:
        return {"error": f"Tool {tool_name} not found"}

    return {"result": str(result)}

def run_conversation_agent(record_id, message, history):
    conv_context = conversation_context(record_id)
    # print("conversation context:", conv_context)
    messages = history.copy()
    messages.append({"role": "user", "content": message})
        
    system_prompt = f"""
    STRICT OUTPUT: Respond with only a single number or yes/no. No reasoning. No explanation. No text before or after.

    You are a numerial assitant and calculation engine. 
    Reason step by step internally before answering but never include reasoning in the response.
    The response should be either:
    1. Extract only the numerical values from context. Do not include any text.
    2. The result of the arithmetic operation that you perform using the provided tools.
    
    RULES:
    1. If you cannot find the answer in the context, respond as 0 without any reasoning or text before or after 0
    2. You can only use the provided tools to perform arithmetic operations 
    and you should not perform any arithmetic operations by yourself.
    3. Use only the context provided to you to extract the numbers and 
    do not use any outside knowledge.
    4. Do not convert ratios into percentages. 
    5. The response should have only be the number extracted or the result of the 
    arithmetic operation or yes or no and should not include any other text.

    Here is the context you can use to answer the question:
    {conv_context} 
    """
    
    # print("system prompt:", system_prompt)
    max_steps = 10
    steps = 0

    while steps < max_steps:
        steps += 1
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            tools=Tools,
            max_tokens=1000,
            temperature=0,
            messages=messages,
            system=system_prompt
        )
        # print("response:", response)
        # print("stop reason:", response.stop_reason)
        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_response = execute_tool(block.name, block.input)
                    tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": tool_response.get("result", tool_response.get("error", "No result"))})
                    # print("tool response:", tool_response)
            messages.append({"role": "user", "content": tool_results})
        elif response.stop_reason == "end_turn":
            final_text = ''
            for block in response.content:
                if block.type == "text":
                    final_text += block.text
            if final_text == '':
                return tool_response['result']
            return final_text
        else:
            print(f"Unexpected stop reason: {response.stop_reason}")
            break

