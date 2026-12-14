import asyncio
from playwright.async_api import async_playwright, Playwright

async def run(playwright: Playwright):
    browser = await playwright.chromium.launch(headless=False)
    context = await browser.new_context()
    page = await context.new_page()
    await page.goto("https://www.newgrounds.com/portal/view/770371")
    async def on_frame(frame):
        print("new frame: ", frame["timestamp"])
    await page.screencast.start(fps=15, on_frame=on_frame)
    await asyncio.sleep(160)
    await page.screencast.stop()

async def main():
    async with async_playwright() as playwright:
        await run(playwright)
asyncio.run(main())