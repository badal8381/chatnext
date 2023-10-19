import frappe
from frappe.utils.pdf import get_pdf


@frappe.whitelist()
def download_pdf(**kwargs):
    try:
        args = frappe._dict(kwargs)

        doc = frappe.get_doc(args.docType, args.name, filters=args.filters)
        html = frappe.get_print(args.docType, args.name, None, doc=doc, no_letterhead="no_letterhead")
        pdf_file = get_pdf(html)
        frappe.local.response.fileContent = pdf_file
        frappe.local.response.filename = f"{args.name}.pdf"
        frappe.local.response.responseType = "download"
    except Exception as e:
        print("Exception Occurred", e)
        frappe.logger('utils').exception(e)
        return e
