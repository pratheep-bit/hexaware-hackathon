# Contributing to FraudGuard AI

Thank you for your interest in contributing to **FraudGuard AI**! This project is an open-source, real-time payment fraud prevention sentinel engine. We welcome contributions from the community.

---

## 1. Code of Conduct

We are committed to providing a welcoming, inclusive, and harassment-free experience for all contributors. Please be respectful and constructive in all interactions.

---

## 2. Getting Started & Development Setup

### 2.1 Prerequisites
* Python 3.11+
* Git
* (Optional) Docker & Docker Compose

### 2.2 Local Environment Setup
1. Fork and clone the repository:
   ```bash
   git clone https://github.com/pratheep-bit/hexaware-hackathon.git
   cd hexaware-hackathon
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python3 -m venv backend/venv
   source backend/venv/bin/activate
   pip install --upgrade pip
   pip install -r backend/requirements.txt websockets wsproto pytest-cov ruff mypy
   ```

3. Launch the local development server:
   ```bash
   ./start.sh
   ```
   Or launch FastAPI directly:
   ```bash
   PYTHONPATH=backend python3 -m uvicorn app.main:app --port 8088 --host 0.0.0.0
   ```

4. Access local portals:
   * **Main Hub**: [http://localhost:8088/](http://localhost:8088/)
   * **Campaign Radar Dashboard**: [http://localhost:8088/campaign_dashboard.html](http://localhost:8088/campaign_dashboard.html)
   * **3-Phone Simulator**: [http://localhost:8088/mobile_simulator.html](http://localhost:8088/mobile_simulator.html)
   * **Swagger API Documentation**: [http://localhost:8088/docs](http://localhost:8088/docs)

---

## 3. Development Workflow

### 3.1 Branching Strategy
* Create a feature branch off `main`:
  ```bash
  git checkout -b feat/your-feature-name
  ```
  or for fixes:
  ```bash
  git checkout -b fix/your-bug-fix
  ```

### 3.2 Running Quality Checks
Before submitting a pull request, run the following verification suite locally:

1. **Linting & Code Formatting**:
   ```bash
   ruff check backend/
   ```

2. **Type Checking**:
   ```bash
   mypy backend/app
   ```

3. **Automated Test Suite & Coverage**:
   ```bash
   PYTHONPATH=backend pytest backend/tests/ --cov=backend/app --cov-report=term-missing
   ```
   *All 29+ test cases must pass, and code coverage must meet the required threshold.*

---

## 4. Submitting Pull Requests

1. Commit your changes with clear, descriptive commit messages following the Conventional Commits specification (e.g. `feat: add adaptive velocity window heuristic`).
2. Push your branch to your fork:
   ```bash
   git push origin feat/your-feature-name
   ```
3. Open a Pull Request against the `main` branch.
4. Fill out the Pull Request template completely, ensuring all checklist items (linting, type safety, unit tests) are satisfied.

---

## 5. Reporting Issues

* For bug reports, use the [Bug Report Template](.github/ISSUE_TEMPLATE/bug_report.md).
* For feature requests, use the [Feature Request Template](.github/ISSUE_TEMPLATE/feature_request.md).
* For security vulnerabilities, please refer to our security policy or email the maintainers directly.
