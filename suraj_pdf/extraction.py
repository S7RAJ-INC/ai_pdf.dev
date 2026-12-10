import json

import frappe
import requests
from frappe.utils import flt, getdate
from pypdf import PdfReader

DOCTYPE = "Invoice PDF"
URL = "https://integrate.api.nvidia.com/v1/chat/completions"
PROMPT = """Extract these fields from the invoice text below.
Reply with only a JSON object with the keys supplier_name, invoice_number,
invoice_date (YYYY-MM-DD) and total_amount (number). Use null if missing.

"""


def read_pdf(file_url):
    path = frappe.get_doc("File", {"file_url": file_url}).get_full_path()
    text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    if not text.strip():
        frappe.throw("No text found. Scanned PDFs are not supported yet.")
    return text


def ask_ai(text):
    s = frappe.get_single("Pdf Extract Settings")
    r = requests.post(
        URL,
        headers={"Authorization": f"Bearer {s.get_password('api_key')}"},
        json={
            "model": s.model,
            "messages": [{"role": "user", "content": PROMPT + text}],
            "max_tokens": 4000,
        },
        timeout=120,
    )
    r.raise_for_status()
    reply = r.json()["choices"][0]["message"]["content"] or ""
    return json.loads(reply[reply.find("{") : reply.rfind("}") + 1])


def extract(name):
    doc = frappe.get_doc(DOCTYPE, name)
    doc.db_set("status", "Extracting", commit=True)
    try:
        data = ask_ai(read_pdf(doc.pdf_file))
        doc.supplier_name = data.get("supplier_name")
        doc.invoice_number = data.get("invoice_number")
        date = data.get("invoice_date")
        doc.invoice_date = getdate(date) if date else None
        doc.total_amount = flt(data.get("total_amount"))
        doc.extracted_json = json.dumps(data, indent=2)
        doc.status = "Extracted"
        doc.error_message = None
        doc.save()
    except Exception as e:
        frappe.db.rollback()
        doc.db_set({"status": "Failed", "error_message": str(e)})
    frappe.db.commit()


@frappe.whitelist()
def start(name):
    frappe.has_permission(DOCTYPE, "write", name, throw=True)
    frappe.enqueue("suraj_pdf.extraction.extract", queue="long", name=name)
