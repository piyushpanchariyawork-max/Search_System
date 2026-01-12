"""
Weight calculation and management for search fields
"""
from typing import Dict, Any, Tuple

def parse_field_weights(query_data: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, float]]:
    """Separate search fields from weight fields and calculate final weights"""
    search_fields = {}
    weight_fields = {}
    
    for key, value in query_data.items():
        if key.endswith('_weight'):
            field_name = key.replace('_weight', '')
            try:
                weight_fields[field_name] = float(value)
            except (ValueError, TypeError):
                weight_fields[field_name] = 0.0
        else:
            if value is not None and str(value).strip() != '':
                search_fields[key] = value
    
    final_weights = calculate_weights(search_fields, weight_fields)
    return search_fields, final_weights

def calculate_weights(search_fields: Dict[str, Any], user_weights: Dict[str, float]) -> Dict[str, float]:
    """Calculate final weights for all search fields"""
    if not search_fields:
        return {}
    
    weighted_fields = set(user_weights.keys())
    unweighted_fields = set(search_fields.keys()) - weighted_fields
    user_weight_total = sum(user_weights.values())
    
    if user_weight_total > 1.0:
        return {field: weight / user_weight_total for field, weight in user_weights.items()}
    
    final_weights = user_weights.copy()
    remaining_weight = 1.0 - user_weight_total
    
    if unweighted_fields:
        weight_per_field = remaining_weight / len(unweighted_fields)
        for field in unweighted_fields:
            final_weights[field] = weight_per_field
    elif user_weight_total != 1.0:
        for field in final_weights:
            final_weights[field] = final_weights[field] / user_weight_total
    
    return final_weights