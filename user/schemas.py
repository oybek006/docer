from typing import Optional
from pydantic import BaseModel, EmailStr


class SignUpSchema(BaseModel):

    username: str
    first_name: str
    email: EmailStr
    password: str

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "username": "Oybek",
                "first_name": "Oybek",
                "email": "kashofkashofiy@gmail.com",
                "password": "admin1234"
            }
        }
    }


class LoginSchema(BaseModel):
    username: str
    password: str

    model_config = {
        "json_schema_extra": {
            "example": {
                "username": "Oybek",
                "password": "admin1234"
            }
        }
    }


class Settings(BaseModel):
    auth_secret_key: str = "fefc6e311cf81c0bade95bf56694467b609ea3d53d242f9083799d910e2db1ca"