from .BaseController import BaseController
from .ProjectController import ProjectController
from langchain_unstructured import UnstructuredLoader
from langchain_pymupdf4llm import PyMuPDF4LLMLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from ..models import ProcessingExtension
from pathlib import Path


class ProcessController(BaseController):
    def __init__(self, project_name: str):
        super().__init__()
        self.project_name = project_name
        self.project_path = ProjectController().get_project_path(project_name=project_name)

    def get_file_asset_extension(self, file_asset_name: str):
        return Path(file_asset_name).suffix

    def get_file_asset_loader(self, file_asset_name: str):
        file_asset_ext = self.get_file_asset_extension(file_asset_name=file_asset_name)
        
        file_asset_path = self.project_path / Path(file_asset_name)
        if not file_asset_path.exists():
            return None

        if file_asset_ext == ProcessingExtension.TXT.value:
            return UnstructuredLoader(file_asset_path, encoding='utf-8')
        if file_asset_ext == ProcessingExtension.PDF.value:
            return PyMuPDF4LLMLoader(file_asset_path)

        return None

    def get_file_asset_content(self, file_asset_name: str):
        loader = self.get_file_asset_loader(file_asset_name)
        if loader:
            return loader.load()

        return None

    def get_file_asset_chunks(self, file_asset_content: list, chunk_size: int=100, chunk_overlap: int=20):
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len
        )

        chunks = splitter.split_documents(file_asset_content)
        return chunks
