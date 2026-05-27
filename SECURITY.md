# Security Policy

## Supported Versions

Security fixes are maintained for the latest `main` branch.

## Reporting a Vulnerability

Do not open public issues for security vulnerabilities. Contact the repository owner through GitHub with:

- affected component
- reproduction steps
- potential impact
- suggested mitigation, if known

## Security Notes

- Do not commit production secrets, raw financial data, or customer identifiers.
- Use environment variables for deployment configuration.
- Restrict CORS origins before public deployment.
- Place the API behind authentication and rate limiting for production use.
- Validate uploaded CSV files and cap maximum upload size at the reverse proxy or platform layer.
