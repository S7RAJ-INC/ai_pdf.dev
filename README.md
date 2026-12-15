# 📄 PDF Dev

<p align="center">
  <strong>Read supplier invoice PDFs with AI and turn them into ERPNext documents.</strong>
  <br />
  A Frappe app that extracts data from a PDF and creates a draft Purchase Invoice or Purchase Receipt.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Framework-Frappe-blue?style=for-the-badge&logo=frappe" alt="Frappe Framework" />
  <img src="https://img.shields.io/badge/Language-Python-yellow?style=for-the-badge&logo=python" alt="Python" />
  <img src="https://img.shields.io/badge/Code%20Style-Ruff-orange?style=for-the-badge" alt="Ruff" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License" />
</p>

---

## 📖 About the Project

**PDF Dev** (`suraj_pdf`) is a Frappe app that reads a supplier invoice PDF with an AI model and fills in the invoice details for you. You attach a PDF to an **Invoice PDF** record, click **Extract Data**, review the result, and create the ERPNext document with one click.

It started as a learning project and is built to be small and easy to read.

## ✨ Features

- **Extract Data** button: sends the PDF to an AI provider as a background job, so the page never freezes. The form refreshes by itself when the job finishes.
- Extracts the supplier name, invoice number, invoice date, line items (description, quantity, rate), tax total and total amount.
- **Scanned PDFs** are supported: pages with no selectable text are rendered to images and sent to the model.
- **Create Supplier** button, shown when the extracted supplier does not exist yet.
- **Create Purchase Invoice** button: a draft with the extracted lines and a tax line (items are created as non-stock items).
- **Create Purchase Receipt** button: a draft with stock items, the company's default warehouse on every line and a tax line.
- Duplicate protection: a second document for the same supplier and invoice number is refused.
- A comment is added to the draft if its total differs from the total printed on the PDF.

## 🤖 AI Providers

| Provider | Status |
|---|---|
| NVIDIA | Supported (works with a free API key from build.nvidia.com) |
| Anthropic | Supported |

The **AI Provider** dropdown also lists other names, but only the two above are implemented. Choosing any other provider shows an "Unknown AI provider" error.

> **Privacy:** the text or page images of every PDF you extract are sent to the AI provider. Use dummy invoices when testing, and check your company's rules before using real ones.

## 🚀 Installation

This app needs a Frappe bench (version 15) with **ERPNext** installed on the site, because it creates ERPNext documents.

### 1. Get the application

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app https://github.com/S7RAJ-INC/ai_pdf.dev --branch main
```

### 2. Install it on your site

```bash
bench --site your-site install-app suraj_pdf
```

### 3. Optional: scanned PDF support

```bash
./env/bin/pip install pymupdf
```

### 4. Configure the AI provider

1. Open **Pdf Extract Settings** in the desk.
2. Choose the **AI Provider**, enter the **Model** ID and your **API Key**, and save. The key is stored as a password in the database and is never written to git.
3. Make sure a default **Company** is set in Global Defaults, and that the company has a warehouse.

## 🧭 How to use it

1. Open **Invoice PDF** and click **Add**.
2. Attach a PDF and save.
3. Click **Extract Data** and wait a few seconds. The status changes from `Pending` to `Extracting` to `Extracted`, or `Failed` with the reason shown in **Error Message**.
4. Check the extracted values and the **Extracted JSON**.
5. If the supplier is new, click **Create Supplier**.
6. Click **Create Purchase Invoice** or **Create Purchase Receipt**.

## 🛠️ Development Setup

This project uses `pre-commit` to keep the code consistent.

```bash
cd apps/suraj_pdf
pre-commit install
```

| Tool | Purpose |
|---|---|
| Ruff | Python linting and formatting |
| ESLint | JavaScript linting |
| Prettier | Code formatting |
| PyUpgrade | Python syntax modernization |
| Pre-commit | Automated code checks |

## 🤝 Contributing

1. Fork this repository.
2. Create a new feature branch.
3. Make your changes and run the pre-commit checks.
4. Commit your changes.
5. Open a Pull Request describing your contribution.

## ⚙️ Continuous Integration (CI)

GitHub Actions runs these checks on every Pull Request:

- **CI / Server:** installs the app on a Frappe version-15 bench and runs its unit tests.
- **Frappe Linter:** runs [Frappe Semgrep Rules](https://github.com/frappe/semgrep-rules).
- **Vulnerable Dependency Check:** runs [pip-audit](https://pypi.org/project/pip-audit/).

## 📂 Project Structure

```text
suraj_pdf/
├── .github/workflows/        # CI and linter workflows
├── .pre-commit-config.yaml
├── pyproject.toml
└── suraj_pdf/
    ├── extraction.py         # PDF reading, extraction job, Create Supplier / Purchase Invoice / Purchase Receipt
    ├── ai_providers.py       # NVIDIA and Anthropic API calls, scanned-page rendering
    ├── hooks.py
    └── pdf_dev/doctype/
        ├── invoice_pdf/          # the document you attach a PDF to
        └── pdf_extract_settings/ # provider, model and API key
```

## 📜 License

This project is licensed under the **MIT License**.

## 👨‍💻 Author

**Suraj Patil (S7RAJ)**

- GitHub: [@s7raj-inc](https://github.com/s7raj-inc)
- Organization: [S7RAJ-INC](https://github.com/S7RAJ-INC)

---

<p align="center">
  <strong>Built with ❤️ using the Frappe Framework.</strong>
  <br />
  <sub>Always learning. Always building. ⚡</sub>
cd ~/frappe-bench/apps/suraj_pdf
git checkout main
git pull
git checkout -b docs/update-readme
cat > README.md << 'EOF'
# 📄 PDF Dev

<p align="center">
  <strong>Read supplier invoice PDFs with AI and turn them into ERPNext documents.</strong>
  <br />
  A Frappe app that extracts data from a PDF and creates a draft Purchase Invoice or Purchase Receipt.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Framework-Frappe-blue?style=for-the-badge&logo=frappe" alt="Frappe Framework" />
  <img src="https://img.shields.io/badge/Language-Python-yellow?style=for-the-badge&logo=python" alt="Python" />
  <img src="https://img.shields.io/badge/Code%20Style-Ruff-orange?style=for-the-badge" alt="Ruff" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License" />
</p>

---

## 📖 About the Project

**PDF Dev** (`suraj_pdf`) is a Frappe app that reads a supplier invoice PDF with an AI model and fills in the invoice details for you. You attach a PDF to an **Invoice PDF** record, click **Extract Data**, review the result, and create the ERPNext document with one click.

It started as a learning project and is built to be small and easy to read.

## ✨ Features

- **Extract Data** button: sends the PDF to an AI provider as a background job, so the page never freezes. The form refreshes by itself when the job finishes.
- Extracts the supplier name, invoice number, invoice date, line items (description, quantity, rate), tax total and total amount.
- **Scanned PDFs** are supported: pages with no selectable text are rendered to images and sent to the model.
- **Create Supplier** button, shown when the extracted supplier does not exist yet.
- **Create Purchase Invoice** button: a draft with the extracted lines and a tax line (items are created as non-stock items).
- **Create Purchase Receipt** button: a draft with stock items, the company's default warehouse on every line and a tax line.
- Duplicate protection: a second document for the same supplier and invoice number is refused.
- A comment is added to the draft if its total differs from the total printed on the PDF.

## 🤖 AI Providers

| Provider | Status |
|---|---|
| NVIDIA | Supported (works with a free API key from build.nvidia.com) |
| Anthropic | Supported |

The **AI Provider** dropdown also lists other names, but only the two above are implemented. Choosing any other provider shows an "Unknown AI provider" error.

> **Privacy:** the text or page images of every PDF you extract are sent to the AI provider. Use dummy invoices when testing, and check your company's rules before using real ones.

## 🚀 Installation

This app needs a Frappe bench (version 15) with **ERPNext** installed on the site, because it creates ERPNext documents.

### 1. Get the application

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app https://github.com/S7RAJ-INC/ai_pdf.dev --branch main
```

### 2. Install it on your site

```bash
bench --site your-site install-app suraj_pdf
```

### 3. Optional: scanned PDF support

```bash
./env/bin/pip install pymupdf
```

### 4. Configure the AI provider

1. Open **Pdf Extract Settings** in the desk.
2. Choose the **AI Provider**, enter the **Model** ID and your **API Key**, and save. The key is stored as a password in the database and is never written to git.
3. Make sure a default **Company** is set in Global Defaults, and that the company has a warehouse.

## 🧭 How to use it

1. Open **Invoice PDF** and click **Add**.
2. Attach a PDF and save.
3. Click **Extract Data** and wait a few seconds. The status changes from `Pending` to `Extracting` to `Extracted`, or `Failed` with the reason shown in **Error Message**.
4. Check the extracted values and the **Extracted JSON**.
5. If the supplier is new, click **Create Supplier**.
6. Click **Create Purchase Invoice** or **Create Purchase Receipt**.

## 🛠️ Development Setup

This project uses `pre-commit` to keep the code consistent.

```bash
cd apps/suraj_pdf
pre-commit install
```

| Tool | Purpose |
|---|---|
| Ruff | Python linting and formatting |
| ESLint | JavaScript linting |
| Prettier | Code formatting |
| PyUpgrade | Python syntax modernization |
| Pre-commit | Automated code checks |

## 🤝 Contributing

1. Fork this repository.
2. Create a new feature branch.
3. Make your changes and run the pre-commit checks.
4. Commit your changes.
5. Open a Pull Request describing your contribution.

## ⚙️ Continuous Integration (CI)

GitHub Actions runs these checks on every Pull Request:

- **CI / Server:** installs the app on a Frappe version-15 bench and runs its unit tests.
- **Frappe Linter:** runs [Frappe Semgrep Rules](https://github.com/frappe/semgrep-rules).
- **Vulnerable Dependency Check:** runs [pip-audit](https://pypi.org/project/pip-audit/).

## 📂 Project Structure

```text
suraj_pdf/
├── .github/workflows/        # CI and linter workflows
├── .pre-commit-config.yaml
├── pyproject.toml
└── suraj_pdf/
    ├── extraction.py         # PDF reading, extraction job, Create Supplier / Purchase Invoice / Purchase Receipt
    ├── ai_providers.py       # NVIDIA and Anthropic API calls, scanned-page rendering
    ├── hooks.py
    └── pdf_dev/doctype/
        ├── invoice_pdf/          # the document you attach a PDF to
        └── pdf_extract_settings/ # provider, model and API key
```

## 📜 License

This project is licensed under the **MIT License**.

## 👨‍💻 Author

**Suraj Patil (S7RAJ)**

- GitHub: [@s7raj-inc](https://github.com/s7raj-inc)
- Organization: [S7RAJ-INC](https://github.com/S7RAJ-INC)

---

<p align="center">
  <strong>Built with ❤️ using the Frappe Framework.</strong>
  <br />
  <sub>Always learning. Always building. ⚡</sub>
</p>
