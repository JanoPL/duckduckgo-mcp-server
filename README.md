# Changelog & Release Notes (v1.0.0)
This document serves as a summary of recent significant changes, refactors, and updates to the project. For complete technical details, implementation logic, and installation instructions, please refer to the original [README_ORIGINAL.md](./README_ORIGINAL.md).
## Release v1.0.0 Summary
The project has transitioned from version `0.4.0` to a stable **v1.0.0** release. This milestone includes a major codebase refactor, modularization of core logic, and enhanced production readiness.
### Key Changes & Refactors
#### 1. Codebase Modularization & Architecture
The codebase has been significantly refactored to improve maintainability and follow a cleaner directory structure:
- **Core Logic Extraction:** Business logic for rate limiting and data models (`SafeSearchMode`, `SearchResult`) has been moved from the main server file into dedicated modules:
    - `src/duckduckgo_mcp_server/core/`
    - `src/duckduckgo_mcp_server/models/`

- **Tool Separation:** Searcher and Fetcher logic are now isolated in `src/duckduckgo_mcp_server/tools/`, making the `server.py` file significantly cleaner and focused solely on MCP protocol handling.
- **Utility Cleanup:** Helper functions (e.g., Cloudflare detection) and constants have been moved to a centralized `utils` directory.

#### 2. Enhanced Production Readiness
- **Structured Logging:** Implemented a dedicated logging utility (`src/duckduckgo_mcp_server/utils/logger.py`). The server now provides structured, timestamped logs to `stderr`, making it compatible with modern cloud logging aggregators.
- **Health Check Endpoint:** Added a new `/health` custom route to the server, allowing orchestrators (like Kubernetes or Docker) to monitor the service status.
- **Improved Error Handling:** Replaced standard `traceback.print_exc()` calls with structured logger exceptions to prevent leaking sensitive stack traces into tool responses.

#### 3. Dependency & Build Optimization
- **Docker Multi-Stage Builds:** The `Dockerfile` was rewritten to use a multi-stage build process. This reduces the final image size and improves security by separating the build environment from the runtime environment.
- **UV Integration:** The Docker build process now uses `uv` for extremely fast and reliable dependency management.
- **Python Version Upgrade:** The project now targets **Python 3.14** in the Docker runtime.

#### 4. Testing & CI/CD Updates
- **Test Suite Refactoring:**
    - Renamed "E2E" tests to **Integration Tests** to better reflect their purpose.
    - Standardized the test directory structure (`tests/unit/`, `tests/integration/`).

- **CI Workflow Optimization:**
    - Updated GitHub Actions workflows to support the new test structure.
    - Streamlined the test matrix to focus on supported Python versions (3.13 and 3.14).
    - _Note: Automated Docker building and PyPI publishing workflows have been removed from CI to streamline the pipeline._

## Quick Reference

| Feature | Status | Detail |
| --- | --- | --- |
| **Version** | `1.0.0` | Stable Release |
| **Python** | `>=3.10` | Tested up to `3.14` |
| **Package Manager** | `uv` | Optimized for speed |
| **Primary Tools** | `search`, `fetch_content` | Now with structured logging |
_For full documentation, please see the [original README](./README_ORIGINAL.md)._