from memory.structured_memory_loader import load_all_structured_memory

if __name__ == "__main__":
    structured = load_all_structured_memory()
    
    print("\n=== Learning Modules ===")
    for name, data in structured["learning"].items():
        print(f"\n-- {name.upper()} --")
        print(f"Summary: {data.get('summary', '[No summary]')}")
        print(f"Core Concepts: {list(data.get('core_concepts', {}).keys())}")