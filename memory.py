from pydantic import BaseModel
from schemas import Query
from typing import List
from typing import Union, Dict, Any
from utils import tool


class MemoryItem(BaseModel):
    info: str 

class MemoryInput(Query):
    pass

class MemoryOutput(BaseModel):
    items : List[MemoryItem] = []

class Memory:
    def __init__(self):
        self.Memory = MemoryOutput(items=[])
    
    @tool()
    def store(self, item: Union[MemoryItem, Dict[str, Any]]):
        '''
        This helps to store the piece of information / user perference to remember 
        '''
        if isinstance(item, dict):
            item = MemoryItem.model_validate(item)
        self.Memory.items.append(item)
        return "Item stored to Memory"
    
    @tool()
    def recall(self) -> str:
        '''
        This returns all the information / user perference that is stored so far.
        '''
        return self.Memory.model_dump_json()
    
    @tool()
    def ask_user_perference(self, query:  Union[MemoryInput, Dict[str, Any]])->str:
        '''
        This Fuction helps to Interact with human to get the necessary information
        '''
        if isinstance(query, dict):
            query = MemoryInput.model_validate(query)
        response = input(f"Human Interaction Needed : \n {query.user_query} \n ")
        return response 

if __name__ == "__main__":

    mem = Memory()
    mem.store(MemoryItem(info='user likes to use pydantic models'))
    perf = mem.ask_user_perference(MemoryInput(**{'user_query': 'do you like dp or recursion ?'}))
    mem.store(MemoryItem(info=perf))
    print(mem.recall())