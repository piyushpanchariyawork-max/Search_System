"""
Vector embedding and similarity operations
"""
import math
from typing import List
from database import DatabaseManager
import config

def get_embedding(text: str) -> List[float]:
    """Generate 1536-dimensional embedding using Azure OpenAI"""
    if not text or text.strip() == "":
        text = "empty"
    
    try:
        openai_client = DatabaseManager.get_openai_client()
        response = openai_client.embeddings.create(
            input=text,
            model=config.AZURE_OPENAI_DEPLOYMENT_NAME
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"Error generating embedding: {e}")
        return [0.0] * 1536

def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """Calculate cosine similarity between two vectors"""
    if not vec1 or not vec2 or len(vec1) != len(vec2):
        return 0.0
    
    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    norm_a = math.sqrt(sum(a * a for a in vec1))
    norm_b = math.sqrt(sum(b * b for b in vec2))
    
    if norm_a == 0 or norm_b == 0:
        return 0.0
    
    return dot_product / (norm_a * norm_b)