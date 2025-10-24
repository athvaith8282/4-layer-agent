from pydantic import BaseModel, Field
from typing import List, Optional
from prompts import Perception_prompt
from llm import generate_json
from schemas import Query
from typing import Union, Dict, Any
from utils import tool

import asyncio

class PerceptionInput(Query):
    pass

class PerceptionOutput(BaseModel):
    intent: str = Field(..., description="The main goal or task to perform")
    framework: Optional[str] = Field(None, description="Any mentioned library or framework")
    target_component: Optional[str] = Field(None, description="The part of the system (function, class, route, etc.)")
    inputs: List[str] = Field(default_factory=list, description="List of input elements mentioned")
    outputs: List[str] = Field(default_factory=list, description="List of expected outputs")
    constraints: List[str] = Field(default_factory=list, description="Rules, limits, or conditions specified")
    complexity: Optional[str] = Field(None, description="Difficulty level of task: easy / medium / hard")
    language: Optional[str] = Field("python", description="Programming language used or implied")  

@tool()
async def extract_facts(query: Union[PerceptionInput, Dict[str, Any]])->str:
    """
    This function Helps to extract intent or facts from the user request
    """
    try: 
        if isinstance(query, dict):
            query = PerceptionInput.model_validate(query)
        response = await generate_json(
            prompt = Perception_prompt.format(
                user_query=query.user_query
                ),
            schema = PerceptionOutput.model_json_schema()
        )
        return response
    except Exception as e:
        return f"error {e}"

if __name__ == "__main__":

    result = asyncio.run(extract_facts(
        {'user_query':'Write a function in python to find odd or even'}
    ))
    print(result)