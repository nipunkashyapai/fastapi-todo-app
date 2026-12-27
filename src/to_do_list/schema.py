from pydantic import BaseModel, ConfigDict, Field, EmailStr
from datetime import datetime


class UserBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace = True
    )

    username: str = Field(
        min_length = 1,
        max_length = 50
    )
    email: EmailStr = Field(max_length = 100)


class UserCreate(UserBase):
    password: str = Field(min_length = 8, max_length = 200)


class UserResponse(UserBase):
    model_config = ConfigDict(
        from_attributes = True
    )

    id: int

class UserUpdate(BaseModel):
    model_config = ConfigDict(
        from_attributes = True,
        str_strip_whitespace = True
    )

    username: str | None = Field(
        default = None,
        min_length = 1,
        max_length = 50
        )
    
    email: EmailStr | None = Field(
        default = None,
        max_length = 100
    )


class TaskBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace = True
    )

    title: str = Field(
        min_length = 1,
        max_length = 100
    )
    description: str = Field(min_length = 1)
    done: bool = Field(default = False)


class TaskCreate(TaskBase):
    user_id: int = Field(gt = 0)

class TaskResponse(TaskBase):
    model_config = ConfigDict(
        from_attributes = True,
    )

    id: int
    user_id: int
    date_created: datetime
    user: UserResponse

class TaskUpdatePUT(TaskBase):
    pass

class TaskUpdatePATCH(TaskBase):
    title: str|None = Field(
            default = None,
            min_length = 1, 
            max_length = 100
            )
    description: str|None = Field(
        default = None,
        min_length = 1
        )
    done: bool|None = Field(default = None)

class Token(BaseModel):
    access_token: str
    token_type: str