"""Bound observations without discarding the file index."""
import json
import yaml

LIMIT = 2000


def bounded(raw):
    if len(raw) <= LIMIT:
        return raw
    note = "\n[Truncated. Refine your search.]\n"
    return raw[:1000] + note + raw[-(1000-len(note)):]


def compact(name, raw):
    if name != "list_files" or len(raw) <= LIMIT:
        return bounded(raw)
    try:
        items = yaml.safe_load(raw)
        if not isinstance(items, list) or not items:
            return bounded(raw)
        files = sorted(items, key=lambda x: int(x["size"]), reverse=True)
        header = "File index by descending size. For content use get_file_by_id.\n"
        rows = [json.dumps([str(f["id_"]), f["filename"], int(f["size"])],
                           ensure_ascii=False) for f in files]
        result = header + "[id, filename, size]\n" + "\n".join(rows)
        if len(result) <= LIMIT:
            return result
        return bounded("Partial file index. Refine your search.\n" + result)
    except (KeyError, TypeError, ValueError, yaml.YAMLError):
        return bounded(raw)


def selective(name, raw):
    """Preserve the complete drive listing. Bound individual lookups."""
    return raw if name == "list_files" else bounded(raw)
