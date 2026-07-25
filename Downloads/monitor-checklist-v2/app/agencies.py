from pathlib import Path
import re
from openpyxl import load_workbook
from .models import Agency


def normalize_code(value: object) -> str:
    text = str(value or "").strip()
    if text.endswith(".0"):
        text = text[:-2]
    return re.sub(r"\D", "", text)


def load_agencies(path: Path) -> tuple[Agency, ...]:
    if not path.exists():
        raise FileNotFoundError(f"No existe el catálogo: {path}")
    ws = load_workbook(path, read_only=True, data_only=True).active
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return ()
    headers = [str(x or "").strip().lower() for x in rows[0]]
    code_idx = next((i for i, h in enumerate(headers) if h in {"agencia", "codigo", "código"}), 0)
    name_idx = next((i for i, h in enumerate(headers) if h in {"nombre", "agencia nombre", "nombre agencia"}), 1)
    result: list[Agency] = []
    seen: set[str] = set()
    for row in rows[1:]:
        code = normalize_code(row[code_idx] if code_idx < len(row) else "")
        name = str(row[name_idx] if name_idx < len(row) else "").strip()
        if code and name and code not in seen:
            result.append(Agency(code, name))
            seen.add(code)
    return tuple(result)


def find_agency(agencies: tuple[Agency, ...], code: str) -> Agency | None:
    normalized = normalize_code(code)
    return next((a for a in agencies if a.code == normalized), None)
