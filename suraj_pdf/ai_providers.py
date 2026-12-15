import base64

import frappe
import requests
from frappe import _

NVIDIA_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
NVIDIA_VISION_MODEL = "nvidia/nemotron-3.5-super-vl-120b-a12b"
MAX_PAGES = 3
MAX_IMAGE_BYTES = 180000


def ask_nvidia(prompt, model, api_key, images=None):
	r = requests.post(
		NVIDIA_URL,
		headers={"Authorization": f"Bearer {api_key}"},
		json={
			"model": NVIDIA_VISION_MODEL if images else model,
			"messages": [{"role": "user", "content": nvidia_content(prompt, images)}],
			"max_tokens": 4000,
		},
		timeout=120,
	)
	r.raise_for_status()
	return r.json()["choices"][0]["message"]["content"] or ""


def ask_anthropic(prompt, model, api_key, images=None):
	r = requests.post(
		ANTHROPIC_URL,
		headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"},
		json={
			"model": model,
			"messages": [{"role": "user", "content": anthropic_content(prompt, images)}],
			"max_tokens": 4000,
		},
		timeout=120,
	)
	r.raise_for_status()
	return "".join(b.get("text", "") for b in r.json()["content"])


def nvidia_content(prompt, images):
	if not images:
		return prompt
	content = [{"type": "text", "text": prompt}]
	for img in images:
		content.append({"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + img}})
	return content


def anthropic_content(prompt, images):
	if not images:
		return prompt
	content = [
		{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": img}}
		for img in images
	]
	content.append({"type": "text", "text": prompt})
	return content


def render_pages(path):
	try:
		import pymupdf as fitz
	except ImportError:
		try:
			import fitz
		except ImportError:
			frappe.throw(_("Scanned PDFs need the pymupdf package. Install it with: pip install pymupdf"))
	doc = fitz.open(path)
	images = []
	try:
		for page in list(doc)[:MAX_PAGES]:
			data = b""
			for zoom, quality in ((1.5, 70), (1.2, 60), (1.0, 50), (0.8, 40)):
				pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
				data = pix.tobytes("jpeg", jpg_quality=quality)
				if len(data) <= MAX_IMAGE_BYTES:
					break
			images.append(base64.standard_b64encode(data).decode())
	finally:
		doc.close()
	return images


PROVIDERS = {"nvidia": ask_nvidia, "anthropic": ask_anthropic}


def ask_ai(prompt, images=None):
	s = frappe.get_single("Pdf Extract Settings")
	ask = PROVIDERS.get((s.ai_provider or "").lower())
	if not ask:
		frappe.throw(_("Unknown AI provider: {0}").format(s.ai_provider))
	if not s.model:
		frappe.throw(_("Set a model in PDF Extract Settings."))
	return ask(prompt, s.model, s.get_password("api_key"), images)
