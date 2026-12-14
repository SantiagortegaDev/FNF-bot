import asyncio
from playwright.async_api import async_playwright, Playwright
from PIL import Image
import io
import cv2
import numpy

alreadystarted=False

async def run(playwright: Playwright):
    browser = await playwright.chromium.launch(headless=False)
    context = await browser.new_context()
    page = await context.new_page()
    await page.goto("https://www.newgrounds.com/portal/view/770371")
    go_image = cv2.imread("go_image.png", cv2.IMREAD_GRAYSCALE)
    print("hi, look at the website i just open, start and select a level")
    print("i will waiting.....")
    await page.mouse.wheel(0, 230)
    async def on_frame(frame):
        global alreadystarted
        #print("new frame: ", frame["timestamp"])
        image = Image.open(io.BytesIO(frame["data"])).convert("RGB")
        screen = cv2.cvtColor(numpy.array(image), cv2.COLOR_RGB2GRAY)

        hsv = cv2.cvtColor(numpy.array(image), cv2.COLOR_RGB2HSV)
        alto = hsv.shape[0]
        ancho = hsv.shape[1]
        centro = hsv[int(alto * 0.25):int(alto * 0.7), int(ancho * 0.3):int(ancho * 0.7)]
        verde = cv2.inRange(centro, (40, 150, 150), (75, 255, 255))
        pixeles = cv2.countNonZero(verde)
        #print("green pixels", pixeles)
        if pixeles > 3000:
          if alreadystarted == False:
              print("level started")
              alreadystarted=True

    await page.screencast.start(fps=5, on_frame=on_frame)
    await asyncio.sleep(1)
    await page.screencast.stop()

async def main():
    async with async_playwright() as playwright:
        await run(playwright)
asyncio.run(main())