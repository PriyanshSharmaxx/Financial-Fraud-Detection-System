"""
CONTRIBUTING.md - Contribution Guidelines
"""

# Contributing to Fraud Detection System

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to the project.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on code and ideas, not individuals
- Help others learn and grow

## Getting Started

### 1. Fork & Clone
```bash
git clone https://github.com/yourusername/fraud-detection.git
cd fraud-detection
```

### 2. Create Feature Branch
```bash
git checkout -b feature/your-feature-name
```

### 3. Set Up Development Environment
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -e .  # Install in editable mode
```

## Development Workflow

### Code Standards

1. **Style Guide**: Follow PEP 8
   ```bash
   black src/ api/ dashboard/
   isort src/ api/ dashboard/
   ```

2. **Type Hints**: Use type annotations
   ```python
   def predict_single(self, features: List[float]) -> Dict[str, Any]:
       pass
   ```

3. **Docstrings**: Google-style docstrings
   ```python
   def function_name(param: str) -> bool:
       """
       Brief description.
       
       Args:
           param: Parameter description
           
       Returns:
           Description of return value
       """
       pass
   ```

### Testing Requirements

- Write tests for new features
- Maintain >85% code coverage
- Run full test suite before submitting PR

```bash
pytest tests/ -v --cov=src --cov=api
```

### Commit Messages

Follow conventional commits:
- `feat: Add new feature`
- `fix: Fix bug`
- `docs: Update documentation`
- `test: Add tests`
- `refactor: Refactor code`
- `style: Format code`
- `chore: Update dependencies`

### Pull Request Process

1. **Update Documentation**
   - Update README if needed
   - Add docstrings
   - Update CHANGELOG

2. **Run Tests**
   ```bash
   python run_tests.py
   ```

3. **Create Pull Request**
   - Clear description
   - Link related issues
   - Reference any relevant discussions

4. **Code Review**
   - Respond to feedback
   - Make requested changes
   - Ensure CI passes

## Areas for Contribution

### High Priority
- [ ] Increase test coverage
- [ ] Performance optimization
- [ ] Bug fixes
- [ ] Documentation improvements

### Medium Priority
- [ ] Feature enhancements
- [ ] Code refactoring
- [ ] DevOps improvements

### Lower Priority
- [ ] UI improvements
- [ ] Example notebooks
- [ ] Configuration optimization

## Reporting Issues

### Bug Reports
Include:
- System information (OS, Python version)
- Exact error message
- Steps to reproduce
- Expected behavior
- Actual behavior

### Feature Requests
Include:
- Use case description
- Proposed solution
- Alternative approaches
- Examples or mockups

## Questions & Support

- Check existing issues and discussions
- Read documentation
- Ask in GitHub discussions
- Email support team

Thank you for contributing!
