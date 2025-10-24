from pydantic import BaseModel
from perception import PerceptionOutput
from memory import MemoryOutput
from prompts import decide_prompt
from typing import Union, Dict, Any
from utils import tool
from llm import generate_json

class DecideInput(BaseModel):
    perception : PerceptionOutput 
    memory: MemoryOutput
    user_query : str

class DecideOutput(BaseModel):

    plan : str 

@tool()
async def decider(param: Union[DecideInput, Dict[str, Any]]):
    '''
    This Function helps to come up with a plan for a given user_query, perception and preferences.
    '''
    try: 
        if isinstance(param, dict):
            param = DecideInput.model_validate(param)
        response = await generate_json(
            prompt = decide_prompt.format(
                user_query=param.user_query,
                perception=param.perception,
                memory=param.memory
                ),
            schema = DecideOutput.model_json_schema()
        )
        return response
    except Exception as e:
        return f"error {e}"