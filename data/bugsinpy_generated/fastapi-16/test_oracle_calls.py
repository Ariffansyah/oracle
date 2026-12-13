import datetime
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel


def test_jsonable_encoder_with_empty_json_encoders():
    class ModelNoEncoders(BaseModel):
        x: int

        class Config:
            json_encoders = {}

    instance = ModelNoEncoders(x=1)
    # This should take the branch where Config.json_encoders is falsy
    result = jsonable_encoder(instance)
    # No assertions; the call itself records the behavior
    _ = result  # silence unused variable warning


def test_jsonable_encoder_with_custom_json_encoders():
    class ModelWithEncoders(BaseModel):
        ts: datetime.datetime

        class Config:
            json_encoders = {datetime.datetime: lambda v: v.isoformat()}

    now = datetime.datetime(2023, 1, 1, 12, 34, 56)
    instance = ModelWithEncoders(ts=now)
    # This should take the branch where Config.json_encoders is truthy
    result = jsonable_encoder(instance)
    _ = result
