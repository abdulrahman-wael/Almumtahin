from pydantic import BaseModel, Field, validator
from bson.objectid import ObjectId
from datetime import datetime

class Asset(BaseModel):
    id: ObjectId | None = Field(None, alias='_id')
    asset_project_id: ObjectId = Field(...)
    asset_size: int = Field(...)
    asset_name: str = Field(..., min_length=1)
    asset_type: str = Field(..., min_length=1)
    asset_config: dict = Field(default=None)
    asset_pushed_at: datetime = Field(default=datetime.utcnow)

    class Config:
        arbitrary_types_allowed = True

    @classmethod
    def get_indexes(cls):
        return [
            {
                'key': [
                    ('asset_name',1),
                    ('asset_project_id',1)
                ],
                'name': 'asset_name_project_id_index_1',
                'unique': True
            },
            {
                'key': [
                    ('asset_project_id', 1)
                ],
                'name': 'asset_project_id_index_1',
                'unique': False
            }
        ]
