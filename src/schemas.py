from typing import Optional
from pydantic import BaseModel, Field

class TravelDetails(BaseModel):
    name: Optional[str] = Field(None, description="Name of the person")
    contact: Optional[str] = Field(None, description="Contact number")
    email: Optional[str] = Field(None, description="Email address")
    destination: Optional[str] = Field(None, description="Travel destination")
    duration: Optional[str] = Field(None, description="Duration of the trip")
    number_of_persons: Optional[int] = Field(None, description="Number of people travelling")
    hotel_preferences: Optional[str] = Field(None, description="Preferences for the hotel")
    attraction_preferences: Optional[str] = Field(None, description="Preferences for attractions")
