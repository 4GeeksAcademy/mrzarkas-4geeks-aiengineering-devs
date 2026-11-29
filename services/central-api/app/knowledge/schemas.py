from pydantic import BaseModel, ConfigDict, Field, StrictStr, field_validator


class KnowledgeQueryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: StrictStr = Field(min_length=1, max_length=512)

    @field_validator("question")
    @classmethod
    def normalize_question(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Nonempty policy question required")
        return value


class KnowledgeQueryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    answer: StrictStr = Field(min_length=1, max_length=8192)
