"""
Product scoring engine for ranking search results
"""
from typing import Dict, Any, List
import config
from vector_utils import cosine_similarity
from numeric_utils import parse_numeric_value, normalize_unit, calculate_numeric_score

class ProductScoringEngine:
    """Calculates weighted scores for product search results"""
    
    def __init__(self):
        self.numeric_tolerances = config.NUMERIC_TOLERANCES
        self.vector_fields = config.VECTOR_FIELDS
        self.numeric_fields = config.NUMERIC_FIELDS
    
    def calculate_numeric_field_score(self, query_value: float, doc_value: float, field: str) -> float:
        """Calculate numeric field score with field-specific tolerance"""
        tolerance = self.numeric_tolerances.get(field, 10.0)
        return calculate_numeric_score(query_value, doc_value, tolerance)
    
    def score_document(self, query_data: Dict[str, Any], field_weights: Dict[str, float], 
                      query_vectors: Dict[str, List[float]], document: Dict[str, Any]) -> float:
        """Calculate total weighted score for a document"""
        
        total_score = 0.0
        total_weight = 0.0
        
        # Score vector fields
        for field in self.vector_fields:
            if field in query_data and field in query_vectors:
                weight = field_weights.get(field, 0.0)
                if weight > 0:
                    doc_vector = document.get(f"{field}_vector", [])
                    
                    if doc_vector:
                        similarity = cosine_similarity(query_vectors[field], doc_vector)
                        # Scale similarity: 0-1 becomes 0-5 for scoring
                        field_score = similarity * weight * 5
                        total_score += field_score
                        total_weight += weight
        
        # Score numeric fields
        for field in self.numeric_fields:
            if field in query_data and query_data[field]:
                weight = field_weights.get(field, 0.0)
                if weight > 0:
                    query_value, query_unit = parse_numeric_value(query_data[field])
                    query_value, _ = normalize_unit(query_value, query_unit)
                    
                    doc_value = document.get(f"{field}_numeric", 0.0)
                    
                    if query_value > 0 and doc_value > 0:
                        numeric_similarity = self.calculate_numeric_field_score(query_value, doc_value, field)
                        field_score = numeric_similarity * weight
                        total_score += field_score
                        total_weight += weight
        
        # Normalize by total weight
        if total_weight > 0:
            return total_score / total_weight
        else:
            return 0.0