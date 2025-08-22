import json
import re
import hashlib
import frappe
from typing import Any, Dict, List, Tuple

BASE_FIELDS = [
    "name",
    "reference_doctype",
    "reference_docname",
    "reference_form",
    "submitted_by",
    "submitted_at",
]

def execute(filters=None) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], None, Dict[str, Any], List[Dict[str, Any]]]:
    filters = filters or {}
    rows = _fetch_rows_cached(filters)
    json_keys = _collect_json_keys(rows)
    inferred_types = _infer_types(rows, json_keys)
    columns = _build_columns(json_keys, inferred_types)
    data = _build_data(rows, json_keys, inferred_types)
    chart = _build_chart(data)
    summary = _build_summary(data)
    return columns, data, None, chart, summary

# ---------- Data fetch (with cache + pagination) ----------

def _fetch_rows_cached(filters: Dict[str, Any]) -> List[Dict[str, Any]]:
    # normalize pagination inputs
    limit_page_length = int(filters.get("limit_page_length") or 50)
    limit_start = int(filters.get("limit_start") or 0)
    if limit_page_length <= 0:
        limit_page_length = 50
    if limit_page_length > 500:
        limit_page_length = 500  # safety cap

    # build a stable cache key from filters (including page+size)
    cache_key = _cache_key("submitted_forms_flat", {
        **filters,
        "limit_page_length": limit_page_length,
        "limit_start": limit_start,
    })

    cached = frappe.cache().get_value(cache_key)
    if cached:
        return cached

    rows = _fetch_rows({**filters, "limit_page_length": limit_page_length, "limit_start": limit_start})
    # short TTL caching (e.g., 120s)
    frappe.cache().set_value(cache_key, rows, expires_in_sec=120)
    return rows

def _cache_key(prefix: str, obj: Dict[str, Any]) -> str:
    # make a deterministic hash of filters for cache key
    data = json.dumps(obj, sort_keys=True, default=str)
    digest = hashlib.md5(data.encode("utf-8")).hexdigest()
    return f"{prefix}:{digest}"

def _fetch_rows(filters: Dict[str, Any]) -> List[Dict[str, Any]]:
    conditions, values = [], {}

    ref_dt = (filters.get("reference_doctype") or "").strip()
    ref_dn = (filters.get("reference_docname") or "").strip()
    ref_form = (filters.get("reference_form") or "").strip()
    submitted_by = (filters.get("submitted_by") or "").strip()

    if ref_dt:
        conditions.append("reference_doctype = %(reference_doctype)s")
        values["reference_doctype"] = ref_dt

    # only filter by name when we know which doctype its name belongs to
    if ref_dn and ref_dt:
        conditions.append("reference_docname = %(reference_docname)s")
        values["reference_docname"] = ref_dn

    if ref_form:
        conditions.append("reference_form = %(reference_form)s")
        values["reference_form"] = ref_form

    if submitted_by:
        conditions.append("submitted_by = %(submitted_by)s")
        values["submitted_by"] = submitted_by

    # inclusive datetime bounds
    if filters.get("submitted_at_from"):
        fval = str(filters["submitted_at_from"])
        values["from"] = f"{fval} 00:00:00" if len(fval)==10 else fval
        conditions.append("submitted_at >= %(from)s")
    if filters.get("submitted_at_to"):
        tval = str(filters["submitted_at_to"])
        values["to"] = f"{tval} 23:59:59" if len(tval)==10 else tval
        conditions.append("submitted_at <= %(to)s")

    where_sql = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    return frappe.db.sql(f"""
        SELECT name, reference_doctype, reference_docname, reference_form,
               submitted_by, submitted_at, form_data_json
        FROM `tabSubmitted Forms`
        {where_sql}
        ORDER BY submitted_at DESC, name DESC
        LIMIT %(limit_page_length)s OFFSET %(limit_start)s
    """, {**values,
          "limit_page_length": int(filters.get("limit_page_length") or 50),
          "limit_start": int(filters.get("limit_start") or 0)}, as_dict=True)

# ---------- JSON flattening & columns ----------

def _collect_json_keys(rows: List[Dict[str, Any]]) -> List[str]:
    keys = set()
    for r in rows:
        payload = _safe_json_load(r.get("form_data_json"))
        if isinstance(payload, dict):
            keys.update(payload.keys())
    return sorted(keys, key=lambda s: s.lower())

def _infer_types(rows: List[Dict[str, Any]], json_keys: List[str]) -> Dict[str, str]:
    types: Dict[str, str] = {}
    for key in json_keys:
        observed = []
        for r in rows:
            payload = _safe_json_load(r.get("form_data_json"))
            v = payload.get(key)
            if v is not None:
                observed.append(v)
        types[key] = _infer_type_from_samples(observed)
    return types

def _infer_type_from_samples(samples: List[Any]) -> str:
    if not samples:
        return "Data"
    if all(_is_boolish(s) for s in samples):
        return "Check"
    if all(_is_intish(s) for s in samples):
        return "Int"
    if all(_is_floatish(s) for s in samples):
        return "Float"
    if all(_is_dateish(s) for s in samples):
        return "Date"
    if all(_is_datetimeish(s) for s in samples):
        return "Datetime"
    return "Data"

def _build_columns(json_keys: List[str], inferred_types: Dict[str, str]) -> List[Dict[str, Any]]:
    columns = [
        {"label": "Submitted Form ID", "fieldname": "name", "fieldtype": "Link", "options": "Submitted Forms", "width": 160},
        {"label": "Reference DocType", "fieldname": "reference_doctype", "fieldtype": "Link", "options": "DocType", "width": 160},
        {"label": "Reference Docname", "fieldname": "reference_docname", "fieldtype": "Dynamic Link", "options": "reference_doctype", "width": 200},
        {"label": "Reference Form", "fieldname": "reference_form", "fieldtype": "Link", "options": "Microapp Form Widget", "width": 180},
        {"label": "Submitted By", "fieldname": "submitted_by", "fieldtype": "Link", "options": "User", "width": 200},
        {"label": "Submitted At", "fieldname": "submitted_at", "fieldtype": "Datetime", "width": 170},
    ]
    for key in json_keys:
        fieldtype = inferred_types.get(key) or "Data"
        columns.append({
            "label": key,
            "fieldname": _safe_fieldname(key),
            "fieldtype": fieldtype,
            "width": 140,
        })
    return columns

def _build_data(rows: List[Dict[str, Any]], json_keys: List[str], inferred_types: Dict[str, str]) -> List[Dict[str, Any]]:
    data = []
    for r in rows:
        base = {k: r.get(k) for k in BASE_FIELDS}
        payload = _safe_json_load(r.get("form_data_json"))
        for key in json_keys:
            fname = _safe_fieldname(key)
            raw = payload.get(key, None)
            val = _coerce_value(raw, inferred_types.get(key, "Data"))
            if isinstance(val, (dict, list)):
                val = json.dumps(val, ensure_ascii=False)
            base[fname] = val if val is not None else ""
        data.append(base)
    return data

# ---------- helpers ----------

def _safe_json_load(txt: Any) -> Any:
    if not txt:
        return {}
    if isinstance(txt, dict):
        return txt
    try:
        return json.loads(txt)
    except Exception:
        return {}

def _safe_fieldname(label: str) -> str:
    s = label.strip().lower()
    s = re.sub(r"[^a-z0-9_]+", "_", s)
    if not s or not s[0].isalpha():
        s = f"f_{s}" if s else "f_"
    return s[:140]

def _is_boolish(v: Any) -> bool:
    if isinstance(v, bool):
        return True
    if isinstance(v, str):
        return v.strip().lower() in {"true", "false", "yes", "no", "0", "1"}
    if isinstance(v, (int, float)):
        return v in (0, 1)
    return False

def _is_intish(v: Any) -> bool:
    try:
        if isinstance(v, float) and not v.is_integer():
            return False
        int(str(v))
        return "." not in str(v)
    except Exception:
        return False

def _is_floatish(v: Any) -> bool:
    try:
        float(str(v))
        return True
    except Exception:
        return False

DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DT_RX = re.compile(r"^\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(:\d{2})?$")

def _is_dateish(v: Any) -> bool:
    return isinstance(v, str) and bool(DATE_RX.match(v.strip()))

def _is_datetimeish(v: Any) -> bool:
    return isinstance(v, str) and bool(DT_RX.match(v.strip()))

def _coerce_value(v: Any, fieldtype: str) -> Any:
    if v is None:
        return None
    if fieldtype == "Check":
        if isinstance(v, bool):
            return 1 if v else 0
        if isinstance(v, (int, float)):
            return 1 if v else 0
        if isinstance(v, str):
            return 1 if v.strip().lower() in {"true", "yes", "1"} else 0
    if fieldtype == "Int":
        try:
            return int(float(str(v)))
        except Exception:
            return v
    if fieldtype == "Float":
        try:
            return float(str(v))
        except Exception:
            return v
    return v

# ---------- small chart & summary ----------

def _build_chart(data: List[Dict[str, Any]]) -> Dict[str, Any]:
    from collections import Counter
    counts = Counter()
    for d in data:
        dt = d.get("submitted_at")
        if not dt:
            continue
        day = str(dt)[:10]
        counts[day] += 1
    if not counts:
        return {}
    labels = sorted(counts.keys())
    values = [counts[k] for k in labels]
    return {"data": {"labels": labels, "datasets": [{"name": "Submissions", "values": values}]},"type": "bar"}

def _build_summary(data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [{"label": "Total Submissions", "value": len(data), "indicator": "Blue"}]
