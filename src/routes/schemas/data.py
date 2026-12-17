from pydantic import BaseModel

class ProcessRequest(BaseModel):
    file_asset_name: str = None
    chunk_size: int | None = 100
    overlap_size: int | None = 20
    do_reset: int | None = 0 # the naming "do_" means it does a change.