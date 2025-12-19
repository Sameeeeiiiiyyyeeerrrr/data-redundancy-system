from fuzzywuzzy import fuzz
from typing import Tuple, List, Dict, Any


def calculate_similarity(text1: str, text2: str, method='token_sort') -> float:
    """
    Calculate similarity score between two text strings
    
    Args:
        text1: First text string
        text2: Second text string
        method: Matching method ('ratio', 'partial', 'token_sort', 'token_set')
        
    Returns:
        Similarity score (0-100)
    """
    if not text1 or not text2:
        return 0.0
    
    # Normalize inputs
    text1 = str(text1).lower().strip()
    text2 = str(text2).lower().strip()
    
    if text1 == text2:
        return 100.0
    
    # Choose matching method
    if method == 'ratio':
        return float(fuzz.ratio(text1, text2))
    elif method == 'partial':
        return float(fuzz.partial_ratio(text1, text2))
    elif method == 'token_sort':
        return float(fuzz.token_sort_ratio(text1, text2))
    elif method == 'token_set':
        return float(fuzz.token_set_ratio(text1, text2))
    else:
        return float(fuzz.ratio(text1, text2))


def check_field_similarity(
    data1: Dict[str, Any], 
    data2: Dict[str, Any], 
    field: str,
    threshold: float = 85.0
) -> Tuple[bool, float]:
    """
    Check if a specific field is similar between two data dictionaries
    
    Args:
        data1: First data dictionary
        data2: Second data dictionary
        field: Field name to compare
        threshold: Similarity threshold (0-100)
        
    Returns:
        Tuple of (is_similar, similarity_score)
    """
    value1 = data1.get(field)
    value2 = data2.get(field)
    
    if value1 is None or value2 is None:
        return False, 0.0
    
    score = calculate_similarity(str(value1), str(value2))
    return score >= threshold, score


def check_overall_similarity(
    data1: Dict[str, Any],
    data2: Dict[str, Any],
    fields: List[str] = None,
    threshold: float = 85.0,
    weights: Dict[str, float] = None
) -> Tuple[bool, float, Dict[str, float]]:
    """
    Check overall similarity between two data dictionaries
    
    Args:
        data1: First data dictionary
        data2: Second data dictionary
        fields: List of fields to compare (if None, compare all common fields)
        threshold: Overall similarity threshold (0-100)
        weights: Optional weights for each field (must sum to 1.0)
        
    Returns:
        Tuple of (is_similar, overall_score, field_scores)
    """
    if fields is None:
        # Get common fields
        fields = list(set(data1.keys()) & set(data2.keys()))
    
    if not fields:
        return False, 0.0, {}
    
    # Default equal weights
    if weights is None:
        weights = {field: 1.0 / len(fields) for field in fields}
    
    field_scores = {}
    weighted_sum = 0.0
    
    for field in fields:
        if field in data1 and field in data2:
            score = calculate_similarity(str(data1[field]), str(data2[field]))
            field_scores[field] = score
            weighted_sum += score * weights.get(field, 0.0)
    
    overall_score = weighted_sum
    is_similar = overall_score >= threshold
    
    return is_similar, overall_score, field_scores


def find_best_match(
    target_data: Dict[str, Any],
    candidates: List[Dict[str, Any]],
    fields: List[str] = None,
    threshold: float = 85.0
) -> Tuple[int, float, Dict[str, Any]]:
    """
    Find the best matching candidate from a list
    
    Args:
        target_data: Data to match against
        candidates: List of candidate data dictionaries
        fields: Fields to compare
        threshold: Minimum similarity threshold
        
    Returns:
        Tuple of (best_index, best_score, best_candidate) or (-1, 0.0, None) if no match
    """
    best_index = -1
    best_score = 0.0
    best_candidate = None
    
    for idx, candidate in enumerate(candidates):
        is_similar, score, _ = check_overall_similarity(
            target_data, 
            candidate, 
            fields=fields,
            threshold=threshold
        )
        
        if score > best_score:
            best_score = score
            best_index = idx
            best_candidate = candidate
    
    if best_score >= threshold:
        return best_index, best_score, best_candidate
    else:
        return -1, 0.0, None
