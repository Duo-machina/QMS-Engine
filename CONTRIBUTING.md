# Contributing to Compliance OS

Thank you for your interest in contributing to Compliance OS! We welcome contributions from the community.

## Getting Started

1. **Fork** the repository on GitHub.
2. **Clone** your fork locally:
   ```bash
   git clone https://github.com/your-username/trustportal.git
   cd trustportal
   ```
3. **Set up** your development environment (see [README.md](README.md)).
4. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Workflow

1. Make your changes.
2. Run the test suite (if applicable):
   ```bash
   python manage.py test
   ```
3. Ensure migrations are up to date:
   ```bash
   python manage.py makemigrations --check
   ```
4. Commit your changes with a clear, descriptive message.
5. Push to your fork and open a **Pull Request**.

## Code Style

- Follow [PEP 8](https://peps.python.org/pep-0008/) for Python code.
- Use meaningful variable and function names.
- Write docstrings for public functions and classes.
- Keep changes focused and minimal.

## Pull Request Guidelines

- Reference any related issues in your PR description.
- Include a clear summary of what your PR does.
- Ensure all tests pass.
- Keep PRs small and reviewable.

## Reporting Issues

- Use the GitHub issue tracker.
- Provide a clear title and description.
- Include steps to reproduce, expected behavior, and actual behavior.
- Include relevant logs or screenshots if applicable.

## License

By contributing to Compliance OS, you agree that your contributions will be licensed under the [Apache License 2.0](LICENSE).