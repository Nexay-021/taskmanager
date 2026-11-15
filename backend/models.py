from pydantic import BaseModel, Field, field_validator

class TaskBase(BaseModel):
    title: str = Field(min_length=1, max_length=30)

    @field_validator("title", mode="before")
    @classmethod
    def clean_title(cls, value):
        if not isinstance(value, str):
            raise ValueError("Value must be a string")
        
        value = value.strip()

        if not value:
            raise ValueError("Title cannot be empty")

        return value  


class TaskCreate(TaskBase):
    pass


class TaskStatusUpdate(BaseModel):
    completed: bool


class TaskReplace(TaskBase):
    completed: bool

class TaskResponse(TaskBase):
    id: str
    completed: bool