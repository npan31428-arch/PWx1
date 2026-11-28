import os
import logging
from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

# Logging सेटअप
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="PW Playwright Fetcher", version="1.0.0")

# Render के Environment वेरिएबल्स
PW_TOKEN = os.environ.get("PW_TOKEN", "").strip()


@app.get("/")
async def root():
    """बेस रूट - यह बताता है कि सर्विस ज़िंदा है।"""
    return {
        "service": "pw-playwright",
        "status": "running",
        "endpoint": "/pw?url=<URL>&token=<TOKEN>",
    }


@app.get("/health")
async def health():
    """Render Health Check के लिए।"""
    return {"status": "healthy"}


@app.get("/pw", response_class=HTMLResponse)
async def pw_fetch(
    url: str = Query(..., description="वह URL जिसे फेच करना है"),
    token: str = Query(..., description="PW_TOKEN (सिक्योरिटी टोकन)"),
):
    """
    Playwright का इस्तेमाल करके दिए गए URL को फेच करके HTML लौटाता है।
    """
    # 1) टोकन वैलिडेशन
    if not PW_TOKEN:
        logger.error("PW_TOKEN environment variable सेट नहीं है!")
        raise HTTPException(
            status_code=500,
            detail="Server misconfiguration: PW_TOKEN not set",
        )

    if token != PW_TOKEN:
        logger.warning("Invalid token attempt")
        raise HTTPException(status_code=401, detail="Invalid token")

    # 2) URL वैलिडेशन
    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="URL must start with http:// or https://")

    logger.info(f"Fetching URL: {url}")

    try:
        async with async_playwright() as p:
            # Render/Linux कंटेनर के लिए ज़रूरी launch args
            browser = await p.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-gpu",
                    "--window-size=1920,1080",
                ],
            )

            context = await browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
                viewport={"width": 1920, "height": 1080},
            )

            page = await context.new_page()

            # नेविगेट करें
            await page.goto(url, wait_until="networkidle", timeout=60000)

            # अगर ज़रूरत हो तो थोड़ा और इंतज़ार करें
            # await page.wait_for_timeout(2000)

            html = await page.content()

            await context.close()
            await browser.close()

            logger.info(f"Successfully fetched: {url} ({len(html)} chars)")
            return HTMLResponse(content=html, status_code=200)

    except PlaywrightTimeoutError:
        logger.error(f"Timeout while loading: {url}")
        raise HTTPException(status_code=504, detail="Timeout while loading URL")

    except Exception as e:
        logger.error(f"Error fetching {url}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch URL: {str(e)}")
