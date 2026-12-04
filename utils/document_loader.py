from pathlib import Path
import re

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "documents.txt"
def load_documents(file_path: str | Path = DEFAULT_DATA_PATH) -> dict[int, str]:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Documents file not found at: {path}")

    content = path.read_text(encoding="utf-8").strip()
    documents: dict[int, str] = {}

    if re.search(r"^\[D\d+\]", content, flags=re.MULTILINE):
        blocks = re.split(r"(?=^\[D\d+\])", content, flags=re.MULTILINE)
        for block in blocks:
            lines = [line.strip() for line in block.strip().splitlines() if line.strip()]
            if not lines:
                continue

            header_match = re.match(r"^\[D(\d+)\]$", lines[0])
            if not header_match:
                continue

            doc_id = int(header_match.group(1))
            body_parts = []
            for line in lines[1:]:
                if line.startswith(("Category:", "Topic:")):
                    continue
                elif line.startswith("Content:"):
                    body_parts.append(line.replace("Content:", "", 1).strip())
                else:
                    body_parts.append(line)

            documents[doc_id] = " ".join(body_parts)

        return dict(sorted(documents.items()))
