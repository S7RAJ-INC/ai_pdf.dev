import json

import frappe
from frappe import _
from frappe.utils import flt, getdate
from pypdf import PdfReader

from suraj_pdf import ai_providers

DOCTYPE = "Invoice PDF"
PROMPT = """Extract these fields from the invoice text below.
Reply with only a JSON object with the keys supplier_name, invoice_number,
invoice_date (YYYY-MM-DD) and total_amount (number). Use null if missing.

"""


def read_pdf(file_url):
	path = frappe.get_doc("File", {"file_url": file_url}).get_full_path()
	text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
	if not text.strip():
		frappe.throw(_("No text found. Scanned PDFs are not supported yet."))
	return text


def ask_ai(text):
	reply = ai_providers.ask_ai(PROMPT + text)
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
	frappe.publish_realtime(
		"invoice_pdf_extracted",
		{"name": name},
		user=frappe.session.user,
		after_commit=True,
	)


@frappe.whitelist(methods=["POST"])
def start(name: str):
	frappe.has_permission(DOCTYPE, "write", name, throw=True)
	frappe.enqueue("suraj_pdf.extraction.extract", queue="long", name=name)
