from pydantic import BaseModel
from prompts import action_prompt
from typing import Union, Dict, Any
from utils import tool
from llm import generate_json

class ActionInput(BaseModel):
    plan : str 

class ActionOutput(BaseModel):
    code : str 

@tool()
async def take_action(act: Union[ActionInput, Dict[str,Any]]):
    '''
    This Function helps to execute the plan and Finsh the task
    '''
    try: 
        if isinstance(act, dict):
            act = ActionInput.model_validate(act)
        response = await generate_json(
            prompt = action_prompt.format(
                    plan = act.plan
                ),
            schema = ActionOutput.model_json_schema()
        )
        return response
    except Exception as e:
        return f"error {e}"