frappe.ui.form.on("Invoice PDF", {
	setup(frm) {
		frappe.realtime.on("invoice_pdf_extracted", (data) => {
			if (frm.doc.name === data.name && !frm.is_dirty()) frm.reload_doc();
		});
	},

	refresh(frm) {
		if (frm.is_new() || !frm.doc.pdf_file) return;

		if (frm.doc.status === "Extracted" && frm.doc.supplier_name) {
			frappe.db
				.get_value("Supplier", { supplier_name: frm.doc.supplier_name }, "name")
				.then((r) => {
					if (r.message && r.message.name) return;
					frm.add_custom_button(__("Create Supplier"), () => {
						frappe.call({
							method: "suraj_pdf.extraction.create_supplier",
							args: { name: frm.doc.name },
							freeze: true,
							callback: () => {
								frappe.show_alert(__("Supplier created"));
								frm.reload_doc();
							},
						});
					});
				});
		}

		if (frm.doc.status === "Extracted") {
			frm.add_custom_button(__("Create Purchase Invoice"), () => {
				frappe.call({
					method: "suraj_pdf.extraction.create_purchase_invoice",
					args: { name: frm.doc.name },
					freeze: true,
					callback: (r) => frappe.set_route("Form", "Purchase Invoice", r.message),
				});
			});

			frm.add_custom_button(__("Create Purchase Receipt"), () => {
				frappe.call({
					method: "suraj_pdf.extraction.create_purchase_receipt",
					args: { name: frm.doc.name },
					freeze: true,
					callback: (r) => frappe.set_route("Form", "Purchase Receipt", r.message),
				});
			});
		}

		frm.add_custom_button(__("Extract Data"), () => {
			frappe.call({
				method: "suraj_pdf.extraction.start",
				args: { name: frm.doc.name },
				callback: () => frappe.show_alert(__("Extraction started")),
			});
		});
	},
});
