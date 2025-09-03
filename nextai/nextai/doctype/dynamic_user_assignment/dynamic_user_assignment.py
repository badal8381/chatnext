# Copyright (c) 2025, Prathamesh Jadhav and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class DynamicUserAssignment(Document):
	pass


@frappe.whitelist()
def fetch_employees_and_users(docname):
    from frappe import _
    import json

    def _normalize_op(op: str) -> str:
        m = (op or "").strip().lower()
        if m in {"=", "==", "eq"}: return "="
        if m in {"!=", "<>", "ne"}: return "!="
        if m in {">", "gt"}: return ">"
        if m in {"<", "lt"}: return "<"
        if m in {">=", "ge"}: return ">="
        if m in {"<=", "le"}: return "<="
        if m in {"like"}: return "like"
        if m in {"not like"}: return "not like"
        if m in {"in"}: return "in"
        if m in {"between"}: return "between"
        if m in {"before"}: return "<"
        if m in {"after"}: return ">"
        raise frappe.ValidationError(_("Unsupported operator: {0}").format(op))

    def _parse_between(val: str):
        if val is None:
            raise frappe.ValidationError(_("Between requires two values"))
        v = val.strip()
        try:
            parsed = json.loads(v)
            if isinstance(parsed, list) and len(parsed) == 2:
                return [parsed[0], parsed[1]]
        except Exception:
            pass
        if ":" in v:
            a, b = v.split(":", 1)
            return [a.strip(), b.strip()]
        if "," in v:
            a, b = v.split(",", 1)
            return [a.strip(), b.strip()]
        raise frappe.ValidationError(_("Between value must be 'start:end', 'start, end' or ['start','end']"))

    def _parse_in_list(val: str):
        if val is None:
            return []
        try:
            parsed = json.loads(val)
            if isinstance(parsed, list):
                return [str(x).strip() for x in parsed]
        except Exception:
            pass
        return [x.strip() for x in str(val).split(",") if x.strip()]

    def _make_like(val: str):
        s = str(val or "")
        if "%" in s or "_" in s:
            return s
        return f"%{s}%"

    doc = frappe.get_doc("Dynamic User Assignment", docname)

    target_dt = "Employee"
    if getattr(doc, "target_type", None):
        target_dt = doc.target_type

    flt = []
    for cond in (doc.assignment_conditions or []):
        fieldname = (cond.field_name or "").strip()
        if not fieldname:
            continue
        op = _normalize_op(cond.operator)
        join = (cond.join_type or "").strip().upper()
        if join == "OR":
            flt.append(["or"])

        if op == "between":
            value = _parse_between(cond.value)
            flt.append([fieldname, "between", value])
        elif op == "in":
            value = _parse_in_list(cond.value)
            if not value:
                # empty IN should short-circuit to no results
                flt.append([fieldname, "in", ["__never__"]])
            else:
                flt.append([fieldname, "in", value])
        elif op in {"like", "not like"}:
            value = _make_like(cond.value)
            flt.append([fieldname, op, value])
        else:
            flt.append([fieldname, op, cond.value])

    doc.set("assigned_users", [])

    employees = frappe.get_all(
        target_dt,
        fields=["name", "user_id"] if target_dt == "Employee" else ["name"],
        filters=flt if flt else None,
        limit_page_length=100000,
    )

    for emp in employees:
        doc.append("assigned_users", {
            "employee_id": emp.get("name"),
            "user_id": emp.get("user_id")
        })

    doc.save(ignore_permissions=True)
    return f"{len(employees)} rows added successfully"
