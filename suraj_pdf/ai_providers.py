import frappe
import requests

NVIDIA_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"


def ask_nvidia(prompt, model, api_key):
    r = requests.post(
        NVIDIA_URL,
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 4000,
        },
        timeout=120,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"] or ""


def ask_anthropic(prompt, model, api_key):
    r = requests.post(
        ANTHROPIC_URL,
        headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"},
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 4000,
        },
        timeout=120,
    )
    r.raise_for_status()
    return "".join(b.get("text", "") for b in r.json()["content"])


PROVIDERS = {"nvidia": ask_nvidia, "anthropic": ask_anthropic}


def ask_ai(prompt):
    s = frappe.get_single("Pdf Extract Settings")
    ask = PROVIDERS.get((s.ai_provider or "").lower())
    if not ask:
        frappe.throw(f"Unknown AI provider: {s.ai_provider}")
    if not s.model:
        frappe.throw("Set a model in PDF Extract Settings.")
    return ask(prompt, s.model, s.get_password("api_key"))
