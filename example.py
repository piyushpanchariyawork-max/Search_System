"""
Example search implementations
"""
from search_system import CosmosProductSearch

def run_search_examples():
    """Run example searches"""
    search_system = CosmosProductSearch()
    
    print("=" * 70)
    print("🔍 OPTIMIZED COSMOS DB HYBRID SEARCH")
    print("=" * 70)
    print("Strategy: Vector search for candidates + Custom weighted scoring")
    print("=" * 70)
    
    # Example 1: Material-focused search
    print("\n1. 🔍 Material-focused search (70% MaterialBody, 30% Capacity)")
    query1 = {
        "MaterialBody": "Glass",
        "MaterialBody_weight": 0.7,
        "Capacity": "500ml",
        "Capacity_weight": 0.3
    }
    results1 = search_system.search_products(query1, top_k=10)
    
    print(f"\n📊 Top {len(results1)} Results:")
    for i, result in enumerate(results1, 1):
        print(f"   {i}. {result.get('Model', 'N/A')} (Score: {result['search_score']:.3f})")
        print(f"      Capacity: {result.get('Capacity', 'N/A')}, Material: {result.get('MaterialBody', 'N/A')}")
    
    # Example 2: Balanced search
    print("\n2. 🔍 Balanced search (40% Material, 30% Capacity, 30% Height)")
    query2 = {
        "MaterialBody": "plastic",
        "MaterialBody_weight": 0.4,
        "Capacity": "300ml",
        "Capacity_weight": 0.3,
        "HeightA": "120mm",
        "HeightA_weight": 0.3
    }
    results2 = search_system.search_products(query2, top_k=5)
    
    print(f"\n📊 Top {len(results2)} Results:")
    for i, result in enumerate(results2, 1):
        print(f"   {i}. {result.get('Model', 'N/A')} (Score: {result['search_score']:.3f})")
        print(f"      Capacity: {result.get('Capacity', 'N/A')}, Material: {result.get('MaterialBody', 'N/A')}, Height: {result.get('HeightA', 'N/A')}")

def interactive_search():
    """Interactive search session"""
    search_system = CosmosProductSearch()
    
    print("🎯 INTERACTIVE HYBRID SEARCH")
    print("Optimized: Vector filtering + Custom weighted scoring")
    
    while True:
        print("\n" + "=" * 60)
        query_data = {}
        
        fields = {
            'MaterialBody': 'Material Body',
            'MaterialCap': 'Material Cap',
            'MaterialPumpOrPippete': 'Material Pump/Pipette',
            'Capacity': 'Capacity (e.g., 500ml)',
            'HeightA': 'Height A (e.g., 120mm)',
            'HeightB': 'Height B',
            'DiameterPhi': 'Diameter',
            'DischargeRate': 'Discharge Rate',
            'remarks': 'Remarks',
            'item': 'Item Type'
        }
        
        for field, display_name in fields.items():
            value = input(f"{display_name}: ").strip()
            if value:
                query_data[field] = value
                weight_input = input(f"   Weight (0.0-1.0, Enter for auto): ").strip()
                if weight_input:
                    try:
                        weight = float(weight_input)
                        if 0 <= weight <= 1:
                            query_data[f"{field}_weight"] = weight
                    except ValueError:
                        pass
        
        if not any(not k.endswith('_weight') for k in query_data.keys()):
            print("No search criteria provided.")
            continue
        
        try:
            top_k = int(input("Number of results (default 10): ") or "10")
        except ValueError:
            top_k = 10
        
        results = search_system.search_products(query_data, top_k)
        
        if not results:
            print("❌ No products found.")
        else:
            print(f"\n📊 FOUND {len(results)} RESULTS:")
            for i, result in enumerate(results, 1):
                print(f"\n{i}. {result.get('Model', 'N/A')} (Score: {result['search_score']:.3f})")
                print(f"   Capacity: {result.get('Capacity', 'N/A')}")
                print(f"   Material: {result.get('MaterialBody', 'N/A')}")
                print(f"   Supplier: {result.get('supplier', 'N/A')}")
        
        cont = input("\nAnother search? (y/n): ").lower()
        if cont != 'y':
            break

if __name__ == "__main__":
    # Uncomment the example you want to run
    run_search_examples()
    # interactive_search()