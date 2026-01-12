"""
Configuration management for Cosmos DB Product Search
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Cosmos DB Configuration
COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT")
COSMOS_KEY = os.getenv("COSMOS_KEY")
COSMOS_DATABASE_NAME = os.getenv("COSMOS_DATABASE_NAME")
COSMOS_CONTAINER_NAME = os.getenv("COSMOS_CONTAINER_NAME")

# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_DEPLOYMENT_NAME = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION")

# Search Configuration
VECTOR_FIELDS = ['MaterialBody', 'MaterialCap', 'MaterialPumpOrPippete', 'remarks', 'item']
NUMERIC_FIELDS = ['Capacity', 'HeightA', 'HeightB', 'DiameterPhi', 'DischargeRate']

# Scoring Configuration
NUMERIC_TOLERANCES = {
    'Capacity': 15.0,
    'HeightA': 10.0,
    'HeightB': 10.0,
    'DiameterPhi': 5.0,
    'DischargeRate': 20.0,
}

# Query Configuration
CANDIDATE_MULTIPLIER = 5
DEFAULT_TOP_K = 10