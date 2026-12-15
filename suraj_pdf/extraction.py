import json

import frappe
from frappe import _
from frappe.utils import flt, getdate
from pypdf import PdfReader

from suraj_pdf import ai_providers

DOCTYPE = "Invoice PDF"
MIN_TEXT_CHARS = 80
PROMPT = """Extract these fields from the invoice text below.
Reply with only a JSON object with the keys supplier_name, invoice_number,
invoice_date (YYYY-MM-DD), total_amount (number) and items (a list of objects
with description, qty and rate as printed, before tax) and tax_total (total tax
amount, number). Use null if missing.

"""


def read_pdf(file_url):
	path = frappe.get_doc("File", {"file_url": file_url}).get_full_path()
	text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
	if not text.strip():
		frappe.throw(_("No text found. Scanned PDFs are not supported yet."))
	return text


def ask_ai(text, images=None):
	reply = ai_providers.ask_ai(PROMPT + text, images)
	return json.loads(reply[reply.find("{") : reply.rfind("}") + 1])


def extract_data(file_url):
	path = frappe.get_doc("File", {"file_url": file_url}).get_full_path()
	text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
	if len(text.strip()) >= MIN_TEXT_CHARS:
		return ask_ai(text)
	return ask_ai("", ai_providers.render_pages(path))


def extract(name):
	doc = frappe.get_doc(DOCTYPE, name)
	doc.db_set("status", "Extracting", commit=True)
	try:
		data = extract_data(doc.pdf_file)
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


@frappe.whitelist(methods=["POST"])
def create_purchase_invoice(name: str):
	frappe.has_permission(DOCTYPE, "read", name, throw=True)
	doc = frappe.get_doc(DOCTYPE, name)
	if doc.status != "Extracted":
		frappe.throw(_("Extract the data first."))

	supplier = frappe.db.get_value("Supplier", {"supplier_name": doc.supplier_name})
	if not supplier:
		frappe.throw(_("Create a Supplier named {0} first.").format(doc.supplier_name))

	if not doc.invoice_number:
		frappe.throw(_("Invoice number is missing."))
	existing = frappe.db.get_value(
		"Purchase Invoice",
		{"supplier": supplier, "bill_no": doc.invoice_number, "docstatus": ["<", 2]},
	)
	if existing:
		frappe.throw(_("Purchase Invoice {0} already exists.").format(existing))

	items = json.loads(doc.extracted_json or "{}").get("items")
	if not items:
		frappe.throw(_("No line items found. Click Extract Data again."))

	company = frappe.defaults.get_user_default("Company")
	if not company:
		frappe.throw(_("Set a default Company in Global Defaults."))

	invoice = frappe.new_doc("Purchase Invoice")
	invoice.company = company
	invoice.supplier = supplier
	invoice.bill_no = doc.invoice_number
	invoice.bill_date = doc.invoice_date
	expense_account = frappe.get_cached_value("Company", company, "default_expense_account")
	for item in items:
		description = item.get("description") or "Item"
		invoice.append(
			"items",
			{
				"item_code": get_item(description),
				"item_name": description[:140],
				"description": description,
				"qty": flt(item.get("qty")) or 1,
				"rate": flt(item.get("rate")),
				"uom": "Nos",
				"conversion_factor": 1,
				"expense_account": expense_account,
			},
		)
	tax_total = flt(json.loads(doc.extracted_json).get("tax_total"))
	if tax_total:
		tax_account = get_tax_account(company)
		if not tax_account:
			frappe.throw(_("No tax account found for {0}. Create an Account of type Tax.").format(company))
		invoice.append(
			"taxes",
			{
				"charge_type": "Actual",
				"account_head": tax_account,
				"description": "Tax (from invoice PDF)",
				"tax_amount": tax_total,
				"category": "Total",
				"add_deduct_tax": "Add",
			},
		)
	invoice.set_missing_values()
	invoice.insert()
	if doc.total_amount and abs(flt(invoice.grand_total) - flt(doc.total_amount)) > 0.05:
		invoice.add_comment(
			"Comment",
			_("Total on the PDF is {0} but this draft totals {1}. Please check.").format(
				doc.total_amount, invoice.grand_total
			),
		)
	return invoice.name


def get_item(description):
	name = description[:140]
	item = frappe.db.get_value("Item", {"item_name": name}) or frappe.db.get_value("Item", name)
	if item:
		return item
	new_item = frappe.new_doc("Item")
	new_item.item_code = name
	new_item.item_name = name
	new_item.item_group = frappe.db.get_single_value("Stock Settings", "item_group") or "All Item Groups"
	new_item.stock_uom = "Nos"
	new_item.is_stock_item = 0
	new_item.insert()
	return new_item.name


def get_tax_account(company):
	return frappe.db.get_value(
		"Account", {"company": company, "account_type": "Tax", "is_group": 0, "disabled": 0}
	)


@frappe.whitelist(methods=["POST"])
def create_supplier(name: str):
	frappe.has_permission("Supplier", "create", throw=True)
	frappe.has_permission(DOCTYPE, "read", name, throw=True)
	supplier_name = (frappe.db.get_value(DOCTYPE, name, "supplier_name") or "").strip()
	if not supplier_name:
		frappe.throw(_("No supplier name was extracted."))
	existing = frappe.db.get_value("Supplier", {"supplier_name": supplier_name})
	if existing:
		return existing
	supplier = frappe.new_doc("Supplier")
	supplier.supplier_name = supplier_name
	supplier.supplier_type = "Company"
	supplier.supplier_group = get_supplier_group()
	supplier.insert()
	return supplier.name


def get_supplier_group():
	default = frappe.db.get_single_value("Buying Settings", "supplier_group")
	if default and not frappe.db.get_value("Supplier Group", default, "is_group"):
		return default
	group = frappe.db.get_value("Supplier Group", {"is_group": 0})
	if not group:
		frappe.throw(_("Create a non-group Supplier Group first."))
	return group


@frappe.whitelist(methods=["POST"])
def create_purchase_receipt(name: str):
	frappe.has_permission(DOCTYPE, "read", name, throw=True)
	doc = frappe.get_doc(DOCTYPE, name)
	if doc.status != "Extracted":
		frappe.throw(_("Extract the data first."))

	supplier = frappe.db.get_value("Supplier", {"supplier_name": doc.supplier_name})
	if not supplier:
		frappe.throw(_("Create a Supplier named {0} first.").format(doc.supplier_name))
	if not doc.invoice_number:
		frappe.throw(_("Invoice number is missing."))
	existing = frappe.db.get_value(
		"Purchase Receipt",
		{"supplier": supplier, "supplier_delivery_note": doc.invoice_number, "docstatus": ["<", 2]},
	)
	if existing:
		frappe.throw(_("Purchase Receipt {0} already exists.").format(existing))

	data = json.loads(doc.extracted_json or "{}")
	items = data.get("items")
	if not items:
		frappe.throw(_("No line items found. Click Extract Data again."))

	company = frappe.defaults.get_user_default("Company")
	if not company:
		frappe.throw(_("Set a default Company in Global Defaults."))
	warehouse = get_warehouse(company)
	if not warehouse:
		frappe.throw(_("No warehouse found for {0}. Create a Warehouse first.").format(company))

	receipt = frappe.new_doc("Purchase Receipt")
	receipt.company = company
	receipt.supplier = supplier
	receipt.supplier_delivery_note = doc.invoice_number
	for item in items:
		description = item.get("description") or "Item"
		receipt.append(
			"items",
			{
				"item_code": get_stock_item(description),
				"item_name": description[:140],
				"description": description,
				"qty": flt(item.get("qty")) or 1,
				"rate": flt(item.get("rate")),
				"uom": "Nos",
				"conversion_factor": 1,
				"warehouse": warehouse,
			},
		)
	tax_total = flt(data.get("tax_total"))
	if tax_total:
		tax_account = get_tax_account(company)
		if not tax_account:
			frappe.throw(_("No tax account found for {0}. Create an Account of type Tax.").format(company))
		receipt.append(
			"taxes",
			{
				"charge_type": "Actual",
				"account_head": tax_account,
				"description": "Tax (from invoice PDF)",
				"tax_amount": tax_total,
				"category": "Total",
				"add_deduct_tax": "Add",
			},
		)
	receipt.set_missing_values()
	receipt.insert()
	if doc.total_amount and abs(flt(receipt.grand_total) - flt(doc.total_amount)) > 0.05:
		receipt.add_comment(
			"Comment",
			_("Total on the PDF is {0} but this draft totals {1}. Please check.").format(
				doc.total_amount, receipt.grand_total
			),
		)
	return receipt.name


def get_stock_item(description):
	name = description[:130] + " (Stock)"
	item = frappe.db.get_value("Item", name)
	if item:
		return item
	new_item = frappe.new_doc("Item")
	new_item.item_code = name
	new_item.item_name = name
	new_item.item_group = frappe.db.get_single_value("Stock Settings", "item_group") or "All Item Groups"
	new_item.stock_uom = "Nos"
	new_item.is_stock_item = 1
	new_item.insert()
	return new_item.name


def get_warehouse(company):
	default = frappe.db.get_single_value("Stock Settings", "default_warehouse")
	if default and frappe.db.get_value("Warehouse", default, "company") == company:
		return default
	filters = {"company": company, "is_group": 0, "disabled": 0}
	return frappe.db.get_value("Warehouse", {**filters, "name": ["like", "Stores%"]}) or frappe.db.get_value(
		"Warehouse", filters
	)
