from pydantic import BaseModel
from typing import Optional, List

class FindingOut(BaseModel):
    id: int
    file_path: str
    line: Optional[int]
    severity: str
    rule: str
    message: str
    class Config:
        from_attributes = True

class ReviewOut(BaseModel):
    id: int
    source: str
    status: str
    summary: Optional[str]
    findings: List[FindingOut] = []
    class Config:
        from_attributes = True
