import sys
from pathlib import Path

# Add parent directory to path so we can import BOT
sys.path.insert(0, str(Path(__file__).parent.parent))

from BOT.retriever import retrieve

test_query = input("Enter a query: ")
retrieved_docs = retrieve(test_query, k=4)
print(f"Retrieved Documents: {retrieved_docs}")
