# 📄 PDF Dev

<p align="center">
  <strong>A Frappe application for PDF development.</strong>
  <br />
  Built with the Frappe Framework.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Framework-Frappe-blue?style=for-the-badge&logo=frappe" alt="Frappe Framework" />
  <img src="https://img.shields.io/badge/Language-Python-yellow?style=for-the-badge&logo=python" alt="Python" />
  <img src="https://img.shields.io/badge/Code%20Style-Ruff-orange?style=for-the-badge" alt="Ruff" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License" />
</p>

---

## 📖 About the Project

**PDF Dev** (`suraj_pdf`) is a Frappe application currently under development.

This repository contains the application source code, development configuration, automated checks and contribution guidelines.

## ✨ Features & Development

- 🧩 Built on the Frappe Framework.
- 🐍 Python-based application development.
- 🎨 ESLint and Prettier for code quality and formatting.
- 🔍 Ruff and PyUpgrade for Python linting and modernization.
- ⚙️ GitHub Actions integration for continuous integration.
- 🔐 Automated security checks using pip-audit.
- 🤝 Open to contributions and improvements.

---

## 🚀 Installation

You can install this application using the [Frappe Bench CLI](https://github.com/frappe/bench).

### 1. Navigate to your Bench directory

```bash
cd $PATH_TO_YOUR_BENCH
```

### 2. Get the application

```bash
bench get-app $URL_OF_THIS_REPO --branch develop
```

### 3. Install the application

```bash
bench install-app suraj_pdf
```

**Note:** Replace `$PATH_TO_YOUR_BENCH` and `$URL_OF_THIS_REPO` with your actual Bench directory and repository URL.

---

## 🛠️ Development Setup

This project uses `pre-commit` to maintain consistent code quality and formatting.

### Install Pre-commit

Follow the official [Pre-commit installation guide](https://pre-commit.com/#installation).

### Enable Git Hooks

```bash
cd apps/suraj_pdf
pre-commit install
```

### Code Quality Tools

The repository uses the following tools:

| Tool | Purpose |
|---|---|
| Ruff | Python linting and formatting |
| ESLint | JavaScript linting |
| Prettier | Code formatting |
| PyUpgrade | Python syntax modernization |
| Pre-commit | Automated code checks |

---

## 🤝 Contributing

Contributions, suggestions and improvements are welcome!

If you would like to contribute:

1. Fork this repository.
2. Create a new feature branch.
3. Make your changes.
4. Run the configured code-quality checks.
5. Commit your changes.
6. Open a Pull Request describing your contribution.

Please ensure your changes follow the project's formatting and linting conventions.

---

## ⚙️ Continuous Integration (CI)

This repository uses GitHub Actions to automate development checks.

### Available Workflows

**1. CI Workflow**
- Installs the application.
- Runs unit tests.
- Executes on pushes to the `develop` branch.

**2. Linters & Security Workflow**
- Runs [Frappe Semgrep Rules](https://github.com/frappe/semgrep-rules).
- Runs [pip-audit](https://pypi.org/project/pip-audit/).
- Executes on every Pull Request.

---

## 📂 Project Structure

```text
suraj_pdf/
│
├── .github/          # GitHub workflows
├── .pre-commit-config.yaml
├── pyproject.toml
├── package.json
├── README.md
└── suraj_pdf/        # Application source code
```

*Note: This is an illustrative structure; adjust it to match the actual repository.*

---

## 📜 License

This project is licensed under the **MIT License**.

---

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
