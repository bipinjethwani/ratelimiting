from pydantic import BaseModel, Field 

class RegisterClientRequest(BaseModel):
    clientId: str = Field(..., description="Unique identifier for the client")
    limitPerMinute: int = Field(..., gt=0, le=1_000_000, description="Maximum number of requests allowed per minute for the client")


class AllowResponse(BaseModel):
    allowed: bool = Field(..., description="Indicates whether the client is allowed to make a request")