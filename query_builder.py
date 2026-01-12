"""
Optimized Cosmos DB query builder
"""
from typing import Dict, Any, List, Tuple
import config
from numeric_utils import parse_numeric_value, normalize_unit

class CosmosOptimizedQueryBuilder:
    """
    Builds optimized Cosmos DB queries using vector search for initial filtering,
    then applies custom scoring in-app
    """
    
    def __init__(self):
        self.vector_fields = config.VECTOR_FIELDS
        self.numeric_fields = config.NUMERIC_FIELDS

    def build_filter_conditions(self, search_fields: Dict[str, Any]) -> str:
        """Build WHERE clause to filter documents with required fields"""
        conditions = []
        
        for field in search_fields.keys():
            if field in self.vector_fields:
                conditions.append(f"IS_DEFINED(c.{field}_vector) AND ARRAY_LENGTH(c.{field}_vector) > 0")
            elif field in self.numeric_fields:
                conditions.append(f"IS_DEFINED(c.{field}_numeric) AND c.{field}_numeric > 0")
        
        if conditions:
            return " AND ".join(conditions)
        return "true"
    
    def build_vector_query(self, search_fields: Dict[str, Any], 
                          query_vectors: Dict[str, List[float]],
                          candidate_multiplier: int = None,
                          top_k: int = None) -> Tuple[str, List[Dict]]:
        """
        Build query using vector search for primary field to get candidates
        Fetch more candidates than needed for post-processing
        """
        if candidate_multiplier is None:
            candidate_multiplier = config.CANDIDATE_MULTIPLIER
        if top_k is None:
            top_k = config.DEFAULT_TOP_K
            
        parameters = []
        
        # Find the primary vector field (first one in search_fields)
        primary_vector_field = None
        for field in self.vector_fields:
            if field in search_fields and field in query_vectors:
                primary_vector_field = field
                break
        
        if not primary_vector_field:
            # No vector fields, use simple filter query
            filter_clause = self.build_filter_conditions(search_fields)
            
            # Add numeric parameters
            for field in self.numeric_fields:
                if field in search_fields:
                    query_value, query_unit = parse_numeric_value(search_fields[field])
                    query_value, _ = normalize_unit(query_value, query_unit)
                    parameters.append({
                        "name": f"@{field}_query",
                        "value": query_value
                    })
            
            # Fetch more candidates for re-ranking
            query = f"""
                SELECT TOP {top_k * candidate_multiplier} 
                    c.id, c.Model, c.Capacity, c.MaterialBody, c.MaterialCap,
                    c.MaterialPumpOrPippete, c.HeightA, c.HeightB, c.DiameterPhi,
                    c.DischargeRate, c.remarks, c.item, c.supplier,
                    c.MaterialBody_vector, c.MaterialCap_vector, 
                    c.MaterialPumpOrPippete_vector, c.remarks_vector, c.item_vector,
                    c.Capacity_numeric, c.HeightA_numeric, c.HeightB_numeric,
                    c.DiameterPhi_numeric, c.DischargeRate_numeric
                FROM c
                WHERE {filter_clause}
            """
            return query, parameters
        
        # Use vector search on primary field
        parameters.append({
            "name": f"@{primary_vector_field}_vector",
            "value": query_vectors[primary_vector_field]
        })
        
        # Add numeric parameters
        for field in self.numeric_fields:
            if field in search_fields:
                query_value, query_unit = parse_numeric_value(search_fields[field])
                query_value, _ = normalize_unit(query_value, query_unit)
                parameters.append({
                    "name": f"@{field}_query",
                    "value": query_value
                })
        
        filter_clause = self.build_filter_conditions(search_fields)
        
        # Fetch more candidates than needed (5x) for re-ranking with custom scoring
        query = f"""
            SELECT TOP {top_k * candidate_multiplier}
                c.id, c.Model, c.Capacity, c.MaterialBody, c.MaterialCap,
                c.MaterialPumpOrPippete, c.HeightA, c.HeightB, c.DiameterPhi,
                c.DischargeRate, c.remarks, c.item, c.supplier,
                c.MaterialBody_vector, c.MaterialCap_vector, 
                c.MaterialPumpOrPippete_vector, c.remarks_vector, c.item_vector,
                c.Capacity_numeric, c.HeightA_numeric, c.HeightB_numeric,
                c.DiameterPhi_numeric, c.DischargeRate_numeric,
                VectorDistance(c.{primary_vector_field}_vector, @{primary_vector_field}_vector) AS vector_distance
            FROM c
            WHERE {filter_clause}
            ORDER BY VectorDistance(c.{primary_vector_field}_vector, @{primary_vector_field}_vector)
        """
        
        return query, parameters