from pydantic import BaseModel

class ToDoRequest(BaseModel):
    name: str
    completed: bool


class ToDoResponse(BaseModel):
    name: str
    completed: bool
    id: int

    model_config = {
        "from_attributes": True
    }
