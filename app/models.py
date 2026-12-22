from typing import Optional
from pydantic import BaseModel


class Job(BaseModel):
    title: str                           # post name or ad title
    source: str                          # e.g. "PPSC", "NTS"
    link: str                            # official ad link (our citation)
    organization: Optional[str] = None   # filled later by AI extraction
    deadline: Optional[str] = None       # filled later, ISO date text