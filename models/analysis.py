from pydantic import BaseModel

class AnalysisResult(BaseModel):
    error_type: str
    component: str
    severity: str
    summary: str

    @classmethod
    def from_dict(cls, data: dict):
        return cls(**data)