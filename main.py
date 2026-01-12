"""
Main entry point for the Cosmos DB Product Search application
"""
import sys
from examples import run_search_examples, interactive_search
from database import DatabaseManager

def show_menu():
    """Display main menu"""
    print("\n" + "=" * 60)
    print("COSMOS DB PRODUCT SEARCH SYSTEM")
    print("=" * 60)
    print("1. Run example searches")
    print("2. Interactive search mode")
    print("3. Exit")
    print("=" * 60)

def main():
    """Main application entry point"""
    try:
        while True:
            show_menu()
            choice = input("\nSelect an option (1-3): ").strip()
            
            if choice == '1':
                run_search_examples()
            elif choice == '2':
                interactive_search()
            elif choice == '3':
                print("\n👋 Goodbye!")
                break
            else:
                print("❌ Invalid option. Please select 1, 2, or 3.")
    
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user. Goodbye!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
    finally:
        DatabaseManager.close_connections()
        sys.exit(0)

if __name__ == "__main__":
    main()