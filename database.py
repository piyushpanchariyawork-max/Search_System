"""
Database client management for Cosmos DB
"""
from azure.cosmos import CosmosClient
from openai import AzureOpenAI
from typing import Optional
import config

class DatabaseManager:
    """Manages Cosmos DB and Azure OpenAI client connections"""
    
    _cosmos_client: Optional[CosmosClient] = None
    _openai_client: Optional[AzureOpenAI] = None
    _container = None
    
    @classmethod
    def get_cosmos_container(cls):
        """Get or create Cosmos DB container client"""
        if cls._container is None:
            cls._cosmos_client = CosmosClient(config.COSMOS_ENDPOINT, config.COSMOS_KEY)
            database = cls._cosmos_client.get_database_client(config.COSMOS_DATABASE_NAME)
            cls._container = database.get_container_client(config.COSMOS_CONTAINER_NAME)
        return cls._container
    
    @classmethod
    def get_openai_client(cls):
        """Get or create Azure OpenAI client"""
        if cls._openai_client is None:
            cls._openai_client = AzureOpenAI(
                api_key=config.AZURE_OPENAI_API_KEY,
                api_version=config.AZURE_OPENAI_API_VERSION,
                azure_endpoint=config.AZURE_OPENAI_ENDPOINT
            )
        return cls._openai_client
    
    @classmethod
    def close_connections(cls):
        """Close all client connections"""
        if cls._cosmos_client:
            cls._cosmos_client.close()
            cls._cosmos_client = None
            cls._container = None
        cls._openai_client = None