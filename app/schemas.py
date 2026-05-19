from pydantic import BaseModel

class ReadResponse(BaseModel):
    digits: str
    liters: int