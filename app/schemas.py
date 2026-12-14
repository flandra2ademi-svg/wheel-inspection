from pydantic import BaseModel, Field, field_validator

VALID_SPEED = set("JKLMNPQRSTUHVWY")


class TireFields(BaseModel):
    width: int | None = Field(default=None, ge=125, le=355)
    aspect_ratio: int | None = Field(default=None, ge=25, le=85)
    rim_diameter: int | None = Field(default=None, ge=12, le=24)
    load_index: int | None = Field(default=None, ge=50, le=130)
    speed_rating: str | None = None

    @field_validator("speed_rating")
    @classmethod
    def check_speed_rating(cls, v):
        if v is None or v.strip() == "":
            return None
        v = v.strip().upper()
        if v not in VALID_SPEED:
            raise ValueError("Speed rating i pavlefshem")
        return v


class InspectionCreate(TireFields):
    image_filename: str | None = Field(default=None, max_length=255)
    ocr_raw_text: str | None = Field(default=None, max_length=2000)
    original: TireFields | None = None