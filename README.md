# PW Playwright Fetcher

A FastAPI + Playwright service that fetches web pages using a headless Chromium browser.

## Endpoint

GET /pw?url=<TARGET_URL>&token=<PW_TOKEN>

## Environment Variables

- `PW_TOKEN` — Secret token required in requests
- `PORT` — Port (default 10000)

## Deploy on Render

Push to GitHub and create a Blueprint on Render — it will auto-detect `render.yaml`.
