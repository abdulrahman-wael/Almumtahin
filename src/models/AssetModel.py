from bson.objectid import ObjectId

from .BaseDataModel import BaseDataModel
from .db_schemas import Asset
from .enums.DataBaseEnums import DataBaseEnum

class AssetModel(BaseDataModel):
    def __init__(self, db_client: object):
        super().__init__(db_client=db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_ASSET_NAME.value]
    
    @classmethod
    async def create_instance(cls, db_client: object):
        instance = cls(db_client)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        all_collections = await self.db_client.list_collection_names()
        if DataBaseEnum.COLLECTION_ASSET_NAME.value not in all_collections:
            self.collection = self.db_client[DataBaseEnum.COLLECTION_ASSET_NAME.value]
            indexes = Asset.get_indexes()
            for index in indexes:
                await self.collection.create_index(
                    index["key"],
                    name=index["name"],
                    unique=index["unique"]
                )

    async def create_asset(self, asset: Asset):
        result = await self.collection.insert_one(asset.model_dump(by_alias=True, exclude_unset=True))
        asset.id = result.inserted_id
        return asset
    
    async def get_all_project_assets(self, asset_project_id: str, asset_type: str):
        asset_records= await self.collection.find({
            "asset_project_id": ObjectId(asset_project_id),
            "asset_type": asset_type
        }).to_list(length=None)

        return [
            Asset(**asset_record)
            for asset_record in asset_records
        ]
    
    async def get_one_asset(self, asset_name: str):
        asset_record = await self.collection.find_one({
            "asset_name": asset_name
        })
        return Asset(**asset_record)