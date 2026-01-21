import sys
print(f"Python: {sys.version}")

try:
    import griffe
    print(f"Griffe imported: {griffe.__file__}")
except ImportError as e:
    print(f"Griffe import failed: {e}")

try:
    import pydantic_ai
    print(f"pydantic_ai imported: {pydantic_ai.__file__}")
except ImportError as e:
    print(f"pydantic_ai import failed: {e}")
except Exception as e:
    print(f"pydantic_ai crashed: {e}")
