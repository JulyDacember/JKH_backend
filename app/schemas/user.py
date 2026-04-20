from pydantic import BaseModel, EmailStr


class UserMe(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: str


class UserMeResponse(BaseModel):
    data: UserMe
