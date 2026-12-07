from pydantic import BaseModel, Field, ConfigDict
class Lead(BaseModel):
    """Invariant: finite bounded numeric features in fixed order; no personal identifiers."""
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)
    quote_usd: float = Field(gt=0, le=5000)
    hours_since_quote: float = Field(ge=0, le=720)
    followups: int = Field(ge=0, le=20)
    recurring: int = Field(ge=0, le=1)
    def vector(self):
        return [self.quote_usd,self.hours_since_quote,self.followups,self.recurring]
LIMITS={'Starter':100,'Pro':500,'Team':2000}
def priority(p):
    if not 0 <= p <= 1: raise ValueError('Invalid probability')
    return 'High' if p >= .7 else 'Medium' if p >= .4 else 'Low'
