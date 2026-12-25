from pydantic import BaseModel, Field

class ProposedFix(BaseModel):
    filename: str = Field(description="The file that needs to be fixed")
    root_cause: str = Field(description="One-sentence explanation of what caused the bug")
    fixed_code: str = Field(description="The complete corrected Python code for the file")