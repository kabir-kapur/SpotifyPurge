from pydantic import BaseModel


class FeatureStatus(BaseModel):
    feature: str
    detail: str
