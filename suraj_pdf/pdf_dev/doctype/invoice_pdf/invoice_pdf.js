frappe.ui.form.on("Invoice PDF", {
	setup(frm) {
		frappe.realtime.on("invoice_pdf_extracted", (data) => {
			if (frm.doc.name === data.name && !frm.is_dirty()) frm.reload_doc();
		});
	},

	refresh(frm) {
		if (frm.is_new() || !frm.doc.pdf_file) return;

		frm.add_custom_button(__("Extract Data"), () => {
			frappe.call({
				method: "suraj_pdf.extraction.start",
				args: { name: frm.doc.name },
				callback: () => frappe.show_alert(__("Extraction started")),
			});
		});
	},
});
