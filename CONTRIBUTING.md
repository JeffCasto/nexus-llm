# Contributing to Nexus

Thank you for your interest in contributing to Nexus! This document provides guidelines and instructions for contributing.

## Development Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/yourusername/nexus-llm.git
   cd nexus-llm
   ```

2. **Backend Setup**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env with your local configuration
   ```

3. **Database Setup**
   ```bash
   python -m app.db.init_db
   python -m app.db.seed
   ```

4. **Frontend Setup**
   ```bash
   cd ../frontend
   npm install
   ```

5. **Run Development Servers**
   ```bash
   # Terminal 1 - Backend
   cd backend
   uvicorn app.main:app --reload

   # Terminal 2 - Frontend
   cd frontend
   npm run dev
   ```

## Code Style

### Python (Backend)
- Follow PEP 8
- Use type hints
- Maximum line length: 100 characters
- Use black for formatting:
  ```bash
  pip install black
  black app/
  ```

### JavaScript/React (Frontend)
- Use ES6+ features
- Follow React best practices
- Use functional components with hooks
- Prettier for formatting:
  ```bash
  npm run format
  ```

## Project Structure

```
nexus-llm/
├── backend/
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── clients/      # LLM client integrations
│   │   ├── db/           # Database models and migrations
│   │   ├── services/     # Business logic
│   │   ├── config.py     # Configuration
│   │   └── main.py       # FastAPI app
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── pages/        # Page components
    │   ├── api.js        # API client
    │   └── App.jsx       # Main app component
    └── package.json
```

## Making Changes

1. **Create a Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Your Changes**
   - Write clean, documented code
   - Add tests for new features
   - Update documentation as needed

3. **Test Your Changes**
   ```bash
   # Backend tests
   cd backend
   pytest

   # Frontend (if tests exist)
   cd frontend
   npm test
   ```

4. **Commit**
   ```bash
   git add .
   git commit -m "feat: add your feature description"
   ```

   Commit message format:
   - `feat:` New feature
   - `fix:` Bug fix
   - `docs:` Documentation changes
   - `style:` Code style changes
   - `refactor:` Code refactoring
   - `test:` Adding tests
   - `chore:` Maintenance tasks

5. **Push and Create PR**
   ```bash
   git push origin feature/your-feature-name
   ```
   Then create a Pull Request on GitHub.

## Adding New Features

### Adding a New LLM Provider

1. Create client in `backend/app/clients/your_provider_client.py`:
   ```python
   from app.clients.base import BaseLLMClient

   class YourProviderClient(BaseLLMClient):
       async def generate(self, prompt, **kwargs):
           # Implementation
           pass

       async def health_check(self):
           # Implementation
           pass
   ```

2. Add provider type to `backend/app/db/models.py`:
   ```python
   class ProviderType(str, enum.Enum):
       # ...
       YOUR_PROVIDER = "your_provider"
   ```

3. Update router service to handle new provider in `backend/app/services/router.py`

4. Update seed script with example models

### Adding New API Endpoints

1. Add route in `backend/app/api/routes.py`
2. Add corresponding schema in `backend/app/schemas.py`
3. Update frontend API client in `frontend/src/api.js`
4. Update UI components as needed

### Adding New Frontend Pages

1. Create page component in `frontend/src/pages/YourPage.jsx`
2. Add route in `frontend/src/App.jsx`
3. Add navigation link in sidebar
4. Create corresponding CSS file

## Testing Guidelines

### Backend Tests

Create tests in `backend/tests/`:

```python
import pytest
from app.services.router import RouterService

def test_routing_decision():
    # Test implementation
    pass
```

Run tests:
```bash
pytest -v
```

### Frontend Tests

Add tests alongside components:

```javascript
import { render, screen } from '@testing-library/react'
import YourComponent from './YourComponent'

test('renders component', () => {
  render(<YourComponent />)
  expect(screen.getByText('Expected Text')).toBeInTheDocument()
})
```

## Documentation

- Update README.md for user-facing changes
- Update DEPLOYMENT.md for deployment-related changes
- Add JSDoc comments for complex functions
- Update API documentation in code

## Pull Request Process

1. Ensure all tests pass
2. Update documentation
3. Add description of changes
4. Reference related issues
5. Request review from maintainers

### PR Checklist

- [ ] Code follows project style guidelines
- [ ] Tests added/updated and passing
- [ ] Documentation updated
- [ ] No breaking changes (or clearly documented)
- [ ] Commits are clean and well-described

## Bug Reports

When filing bug reports, include:

1. **Description**: Clear description of the bug
2. **Steps to Reproduce**: Exact steps to reproduce the issue
3. **Expected Behavior**: What should happen
4. **Actual Behavior**: What actually happens
5. **Environment**:
   - OS and version
   - Python version
   - Node.js version
   - Browser (for frontend issues)
6. **Logs**: Relevant error messages or logs
7. **Screenshots**: If applicable

## Feature Requests

When requesting features:

1. **Use Case**: Describe the problem you're trying to solve
2. **Proposed Solution**: How you envision the feature working
3. **Alternatives**: Other solutions you've considered
4. **Additional Context**: Any other relevant information

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Assume good intentions

## Questions?

- Open an issue for questions
- Check existing issues and documentation first
- Be specific and provide context

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
