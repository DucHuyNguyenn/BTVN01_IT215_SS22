from pydantic import Field,BaseModel


class RegisterForm(BaseModel):
    username:str = Field(min_length=1)
    password:str = Field(min_length=8)

class LoginForm(RegisterForm):
    pass