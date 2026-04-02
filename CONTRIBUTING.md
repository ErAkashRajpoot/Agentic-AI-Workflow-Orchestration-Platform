# Contributing to Agentic AI Workflow Orchestration Platform

Thank you for your interest in contributing! This guide will help you get started.

## 🚀 Getting Started

1. **Fork** the repository
2. **Clone** your fork:
   ```bash
   git clone https://github.com/<your-username>/Agentic-AI-Workflow-Orchestration-Platform.git
   ```
3. **Create a branch** for your feature or bugfix:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## 🛠️ Development Setup

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate    # or venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env        # Add your API keys
python app.py
```

### Frontend
```bash
cd Frontend
npm install
npm run dev
```

## 📐 Code Style

- **Python**: Follow [PEP 8](https://peps.python.org/pep-0008/). Use type hints where possible.
- **JavaScript/React**: Follow the ESLint configuration included in the project.
- **Commits**: Use clear, descriptive commit messages. Prefix with a category:
  - `feat:` — New feature
  - `fix:` — Bug fix
  - `docs:` — Documentation
  - `refactor:` — Code refactoring
  - `test:` — Adding or updating tests

## 📝 Pull Request Process

1. Ensure your code runs without errors
2. Update documentation if your changes affect the API or configuration
3. Write a clear PR description explaining **what** you changed and **why**
4. Link any related issues

## 🐛 Reporting Issues

When opening an issue, please include:
- A clear title and description
- Steps to reproduce the issue
- Expected vs. actual behavior
- Environment details (OS, Python version, Node version)

## 💡 Feature Requests

We welcome feature ideas! Please open an issue with the `enhancement` label and describe:
- The problem your feature would solve
- Your proposed solution
- Any alternatives you've considered

## 📄 License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
