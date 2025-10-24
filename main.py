from perception import extract_facts 
from memory import Memory 
from decide import decider
from actioner import take_action
from utils import ToolRegistry
import json
from prompts import get_system_prompt
from llm import generate_text
import asyncio
from logging_config import setup_logging, get_logger

# Configure logging with Loguru
setup_logging(level="INFO")
logger = get_logger(__name__)

max_iterations = 10
iteration = 0
iteration_response = []

def reset_state():
    """Reset all global variables to their initial state"""
    global iteration, iteration_response
    iteration = 0
    iteration_response = []

async def main():
    reset_state()  # Reset at the start of main
    
    # Create tool registry
    registry = ToolRegistry()
    
    # Register standalone function
    registry.register_function(extract_facts, "extract_facts")
    
    # Create Memory instance and register its method
    mem = Memory()
    registry.register_class_method(mem, "store", "store")

    registry.register_class_method(mem, "recall", "recall")

    registry.register_class_method(mem, "ask_user_perference", "ask_user_perference")

    registry.register_function(decider, "decider")

    registry.register_function(take_action, "take_action")

    
    # Show available tools
    logger.info(f"Available tools: {registry.get_available_tools()}")
    
    # Show tool descriptions
    logger.info("Tool descriptions:")
    for name, desc in registry.list_tools().items():
        logger.info(f"  - {name}: {desc}")
    
    # Get LLM tools format
    logger.info("=== LLM tool definitions (JSON schema) ===")
    llm_tools = registry.get_llm_tools()
    
    tools_description = json.dumps(llm_tools, indent=2)

    logger.info("Starting iteration loop...")
    
    # Get initial query from user
    query = input("Enter your query: ")
    current_query = query
                
    # Use global iteration variables
    global iteration
    
    while iteration < max_iterations:
        logger.info(f"--- Iteration {iteration + 1} ---")
        if iteration == 0:
            current_query = query
        else:
            current_query = query + "\n\n" + " ".join(iteration_response)
            current_query = current_query + "  What should I do next?"

        # Get model's response with timeout
        logger.info("Preparing to generate LLM response...")
        
        # Create prompt using the function from prompts.py
        prompt = get_system_prompt(current_query, tools_description)
        try:
            response = await generate_text(prompt)
            response_text = response.strip()
            logger.info(f"LLM Response: {response_text}")
            
            # Find the FUNCTION_CALL line in the response
            for line in response_text.split('\n'):
                line = line.strip()
                if line.startswith("FUNCTION_CALL:"):
                    response_text = line
                    break
            
        except Exception as e:
            logger.error(f"Failed to get LLM response: {e}")
            break


        if response_text.startswith("FUNCTION_CALL:"):
            try:
                _, function_info = response_text.split(":", 1)
                function_info = json.loads(function_info)
                func_name = function_info.get('name', 'unknown')
                func_arguments = function_info.get('arguments', {})

                logger.info(f"Attempting to call tool: {func_name} with arguments: {func_arguments}")
                
                # Check if tool exists in registry
                if func_name in registry.get_available_tools():
                    try:
                        # Execute the tool using registry (now async)
                        tool_result = await registry.call_tool(func_name, **func_arguments)
                        logger.info(f"Tool execution successful. Result: {tool_result}")
                        
                        # Append result to iteration_response
                        iteration_response.append(json.dumps({
                            "tool_name": func_name,
                            "arguments": func_arguments,
                            "result": tool_result
                        }))
                        
                        # Increment iteration
                        iteration += 1
                        
                    except Exception as e:
                        logger.error(f"Error executing tool {func_name}: {e}")
                        iteration_response.append(json.dumps({
                            "tool_name": func_name,
                            "arguments": func_arguments,
                            "error": str(e)
                        }))
                        iteration += 1
                else:
                    logger.warning(f"Tool '{func_name}' not found in registry")
                    iteration_response.append(json.dumps({
                        "tool_name": func_name,
                        "arguments": func_arguments,
                        "error": f"Tool '{func_name}' not found in registry"
                    }))
                    iteration += 1

            except Exception as e:
                logger.error(f"Failed to parse function call: {e}")
                iteration_response.append(json.dumps({
                    "error": f"Failed to parse function call: {e}"
                }))
                iteration += 1
        elif response_text.startswith("FINAL_ANSWER:"):
            logger.info("LLM provided final answer, ending loop")
            final_answer = response_text.split(":", 1)[1].strip()
            logger.info(f"Final Answer: {final_answer}")
            break
        else:
            logger.warning("No function call or final answer detected in response")
            logger.warning(f"Response was: {response_text}")
            iteration += 1
    
    logger.info(f"Loop completed after {iteration} iterations")
    logger.info("Final iteration responses:")
    for i, response in enumerate(iteration_response):
        logger.info(f"  {i+1}: {response}")






if __name__ == "__main__":
    asyncio.run(main())
