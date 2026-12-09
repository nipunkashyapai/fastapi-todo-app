from pydantic import BaseModel, ConfigDict, Field

class TaskBase(BaseModel):
    title: str = Field(
        min_length = 1,
        max_length = 100
    )
    description: str = Field(min_length = 1)
    done: bool = False

class TaskCreate(TaskBase):
    pass

class TaskResponse(TaskBase):
    model_config = ConfigDict(from_attributes = True)
    id: int
