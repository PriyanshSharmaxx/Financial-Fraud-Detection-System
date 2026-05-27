# Roadmap

## Near-Term Upgrades

- Add authenticated API access with API keys or OAuth2.
- Add dashboard authentication for analyst workflows.
- Add configurable CSV upload size limits and async batch jobs.
- Add model metadata cards with training date, dataset version, and threshold policy.
- Add golden sample CSV fixtures for reproducible demos.

## Performance Improvements

- Cache loaded artifacts once per process.
- Use vectorized preprocessing for all CSV paths.
- Stream large CSV processing in background workers.
- Persist batch prediction jobs and download links.
- Add Redis-backed task status for long-running uploads.

## Security Enhancements

- Restrict CORS origins in production.
- Add request rate limiting.
- Validate file MIME type and upload size at the gateway layer.
- Add audit logs for every prediction and CSV export.
- Encrypt stored artifacts and logs containing transaction metadata.

## Model Governance

- Add model registry integration.
- Track feature schema versions.
- Store prediction explainability artifacts.
- Add drift monitoring and alerting.
- Add threshold calibration reports by fraud type and channel.
