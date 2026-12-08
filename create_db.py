from pathlib import Path
import chromadb

HERE = Path(__file__).parent
ROLES = ["hr", "manager", "finance", "employee"]
ACCESS = {  # folder -> roles allowed to read it
    "everyone": ROLES,
    "reviews": ["hr", "manager"],
    "salary": ["hr", "finance"],
    "hr_only": ["hr"],
}

client = chromadb.PersistentClient(path=str(HERE / "db"))
collection = client.get_or_create_collection("nimbus")

for folder, allowed in ACCESS.items():
    for file in (HERE / "docs" / folder).glob("*.txt"):
        collection.upsert(
            ids=[file.stem],
            documents=[file.read_text(encoding="utf-8")],
            metadatas=[{f"role_{r}": r in allowed for r in ROLES}],
        )

print("Documents stored:", collection.count())
