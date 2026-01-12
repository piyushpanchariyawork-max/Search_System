# Cosmos DB Product Search System

A modular, optimized product search system using Azure Cosmos DB vector search and custom weighted scoring.

## Architecture

The codebase is organized into focused modules:

```
project/
├── config.py                 # Configuration management
├── database.py               # Database client management
├── vector_utils.py           # Vector operations (embeddings, similarity)
├── numeric_utils.py          # Numeric parsing and comparison
├── weight_manager.py         # Search field weight management
├── query_builder.py          # Cosmos DB query construction
├── scoring_engine.py         # Product scoring and ranking
├── search_system.py          # Main search orchestration
├── examples.py               # Usage examples and demos
├── main.py                   # Application entry point
├── requirements.txt          # Python dependencies
└── .env                      # Environment configuration (create this)
```

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create `.env` file:**
   ```env
   COSMOS_ENDPOINT=your_cosmos_endpoint
   COSMOS_KEY=your_cosmos_key
   COSMOS_DATABASE_NAME=your_database
   COSMOS_CONTAINER_NAME=your_container
   
   AZURE_OPENAI_ENDPOINT=your_openai_endpoint
   AZURE_OPENAI_API_KEY=your_openai_key
   AZURE_OPENAI_DEPLOYMENT_NAME=your_deployment_name
   AZURE_OPENAI_API_VERSION=2024-02-01
   ```

## Usage

### Running the Application

```bash
python main.py
```

This launches an interactive menu with options to:
- Run example searches
- Enter interactive search mode
- Exit

### Programmatic Usage

```python
from search_system import CosmosProductSearch

# Initialize search system
search = CosmosProductSearch()

# Perform a search
results = search.search_products({
    "MaterialBody": "Glass",
    "MaterialBody_weight": 0.7,
    "Capacity": "500ml",
    "Capacity_weight": 0.3
}, top_k=10)

# Process results
for result in results:
    print(f"{result['Model']}: {result['search_score']:.3f}")
```

## Module Descriptions

### `config.py`
Centralized configuration for database connections, search parameters, and tolerances.

### `database.py`
Singleton-pattern database client management for Cosmos DB and Azure OpenAI connections.

### `vector_utils.py`
Vector embedding generation and cosine similarity calculations.

### `numeric_utils.py`
Parsing numeric values with units (e.g., "500ml", "120mm") and calculating numeric similarity scores.

### `weight_manager.py`
Manages field weights for search queries, automatically distributing weights when not fully specified.

### `query_builder.py`
Constructs optimized Cosmos DB queries using vector search for candidate retrieval.

### `scoring_engine.py`
Calculates weighted scores combining vector similarity and numeric field matching.

### `search_system.py`
Main orchestrator that coordinates all components to execute searches.

### `examples.py`
Demonstration scripts showing various search scenarios and interactive mode.

## Search Strategy

1. **Vector Filtering**: Uses Cosmos DB vector search to retrieve candidates (5x requested count)
2. **Custom Scoring**: Applies weighted scoring to all candidates in-memory
3. **Re-ranking**: Sorts by final score and returns top K results

This hybrid approach optimizes for both performance and accuracy.

## Field Weights

Weights can be specified per field (0.0-1.0). If weights don't sum to 1.0:
- **Under 1.0**: Remaining weight distributed equally to unweighted fields
- **Over 1.0**: Weights normalized to sum to 1.0

Example:
```python
{
    "MaterialBody": "plastic",
    "MaterialBody_weight": 0.5,  # 50% importance
    "Capacity": "300ml"           # Gets remaining 50%
}
```

## Supported Fields

**Vector Fields** (text-based):
- MaterialBody, MaterialCap, MaterialPumpOrPippete
- remarks, item

**Numeric Fields** (with units):
- Capacity (ml, l, cl)
- HeightA, HeightB, DiameterPhi (mm, cm, m)
- DischargeRate

## Extending the System

To add new fields:
1. Add field names to `config.py` (VECTOR_FIELDS or NUMERIC_FIELDS)
2. Add tolerance for numeric fields in NUMERIC_TOLERANCES
3. Ensure Cosmos DB documents have corresponding `{field}_vector` or `{field}_numeric` properties

## License

[Your License Here]