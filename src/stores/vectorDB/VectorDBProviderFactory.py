from ...controllers import BaseController
from ...helpers.config import get_settings, Settings
from .providers import QdrantDBProvider
from .VectorDBEnums import VectorDBEnums, DistanceMethodEnums
class VectorDBFactory:
    def __init__(self, config: Settings = get_settings()):
        self.config = config
    def create(self, vectorDB: str):
        controller = BaseController()
        if vectorDB == VectorDBEnums.QUDRANT.value:
            return QdrantDBProvider(
                db_path=controller.db_path,
                distance_method=DistanceMethodEnums.COSINE.value
            )
            