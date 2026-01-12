"""
Main product search system
"""
from typing import Dict, Any, List
import config
from database import DatabaseManager
from query_builder import CosmosOptimizedQueryBuilder
from scoring_engine import ProductScoringEngine
from weight_manager import parse_field_weights
from vector_utils import get_embedding

class CosmosProductSearch:
    """Optimized product search using Cosmos DB vector filtering + custom scoring"""
    
    def __init__(self):
        self.query_builder = CosmosOptimizedQueryBuilder()
        self.scoring_engine = ProductScoringEngine()
    
    def search_products(self, query_data: Dict[str, Any], top_k: int = None) -> List[Dict[str, Any]]:
        """
        Optimized search using Cosmos DB vector filtering + custom scoring
        
        Strategy:
        1. Use vector search in Cosmos DB to get top candidates (5x top_k)
        2. Apply custom weighted scoring on candidates in-app
        3. Re-rank and return top_k results
        """
        if top_k is None:
            top_k = config.DEFAULT_TOP_K
            
        # Parse query data
        search_fields, field_weights = parse_field_weights(query_data)
        
        print(f"🔍 Executing optimized hybrid search...")
        print(f"📝 Search fields: {search_fields}")
        print(f"⚖️ Field weights: {field_weights}")
        
        # Generate query vectors
        query_vectors = {}
        for field in self.query_builder.vector_fields:
            if field in search_fields:
                print(f"   Generating embedding for {field}...")
                query_vectors[field] = get_embedding(search_fields[field])
        
        # Build and execute Cosmos DB query (gets 5x candidates for re-ranking)
        query, parameters = self.query_builder.build_vector_query(
            search_fields, query_vectors, config.CANDIDATE_MULTIPLIER, top_k
        )
        
        print(f"\n📋 Fetching {top_k * config.CANDIDATE_MULTIPLIER} candidates from Cosmos DB...")
        
        try:
            container = DatabaseManager.get_cosmos_container()
            candidates = list(container.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=True
            ))
            
            print(f"✅ Retrieved {len(candidates)} candidates from Cosmos DB")
            
            if not candidates:
                print("❌ No candidates found matching filter criteria")
                return []
            
            # Score all candidates with custom weighted scoring
            print(f"🎯 Applying custom weighted scoring to candidates...")
            
            scored_results = []
            for candidate in candidates:
                try:
                    score = self.scoring_engine.score_document(
                        search_fields, field_weights, query_vectors, candidate
                    )
                    
                    if score > 0:
                        # Clean up candidate before returning (remove vector fields to reduce size)
                        result = {k: v for k, v in candidate.items() 
                                if not k.endswith('_vector') and not k.endswith('_numeric')}
                        result['search_score'] = score
                        result['field_weights_used'] = field_weights
                        scored_results.append(result)
                except Exception as e:
                    print(f"⚠️ Error scoring candidate {candidate.get('id')}: {e}")
                    continue
            
            # Sort by custom score
            scored_results.sort(key=lambda x: x['search_score'], reverse=True)
            
            # Return top K
            final_results = scored_results[:top_k]
            
            print(f"✅ Returning top {len(final_results)} results after re-ranking")
            
            return final_results
            
        except Exception as e:
            print(f"❌ Error executing search: {e}")
            return []
    
    def get_field_statistics(self) -> Dict[str, Any]:
        """Get statistics about available fields"""
        try:
            query = """
                SELECT 
                    COUNT(1) as total_count,
                    COUNT(c.MaterialBody) as MaterialBody_count,
                    COUNT(c.Capacity) as Capacity_count
                FROM c
            """
            
            container = DatabaseManager.get_cosmos_container()
            results = list(container.query_items(
                query=query,
                enable_cross_partition_query=True
            ))
            
            if results:
                return results[0]
            return {}
            
        except Exception as e:
            print(f"Error getting statistics: {e}")
            return {}