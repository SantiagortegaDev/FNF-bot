import asyncio
from playwright.async_api import async_playwright, Playwright
from PIL import Image
import io
import cv2
import numpy

alreadystarted=False

async def run(playwright: Playwright):
    browser = await playwright.chromium.launch(headless=False)
    context = await browser.new_context(viewport={"width": 1259, "height": 742})
    page = await context.new_page()
    await page.goto("https://www.newgrounds.com/portal/view/770371")
    go_image = cv2.imread("go_image.png", cv2.IMREAD_GRAYSCALE)
    downkeys = [False, False, False, False]
    columnas = [(690, 780), (805, 893), (921, 1008), (1035, 1123)]
    keys = ["ArrowLeft", "ArrowDown", "ArrowUp", "ArrowRight"]
    colorkeys = [((150, 100, 160), (170, 200, 235)), ((80, 200, 200), (100, 255, 255)), ((50, 170, 170), (70, 255, 255)), ((172, 170, 170), (180, 255, 255))]
    print("hi, look at the website i just open, start and select a level")
    print("i will waiting.....")
    await page.mouse.wheel(0, 230)
    async def on_frame(frame):
        global alreadystarted
        image = Image.open(io.BytesIO(frame["data"])).convert("RGB")
        hsv = cv2.cvtColor(numpy.array(image), cv2.COLOR_RGB2HSV)
        height = hsv.shape[0]
        width = hsv.shape[1]
        center = hsv[int(height * 0.25):int(height * 0.7), int(width * 0.3):int(width * 0.7)]
        green = cv2.inRange(center, (40, 150, 150), (75, 255, 255))
        pixels = cv2.countNonZero(green)
        if pixels > 3000:
          if alreadystarted == False:
              print("level started")
              alreadystarted=True

    async def press(tecla):
        await asyncio.sleep(0.2)
        await page.keyboard.down(tecla)

    async def drop(tecla):
        await asyncio.sleep(0.2)
        await page.keyboard.up(tecla)

    async def on_frame2(frame):
        image = Image.open(io.BytesIO(frame["data"])).convert("RGB")
        image2 = numpy.array(image)
        ex = image.size[0] / 1259
        ey = image.size[1] / 742
        for i in range(4):
            if colorkeys[i] == None:
                continue
            x1, x2 = columnas[i]
            area = image2[int(150 * ey):int(205 * ey), int(x1 * ex):int(x2 * ex)]
            area = cv2.cvtColor(area, cv2.COLOR_RGB2HSV)
            color = cv2.inRange(area, colorkeys[i][0], colorkeys[i][1])
            pixels = cv2.countNonZero(color)
            if pixels > 300 and downkeys[i] == False:
                print("DOWN", keys[i], pixels)
                asyncio.create_task(press(keys[i]))
                downkeys[i] = True
            if pixels < 50 and downkeys[i] == True:
                asyncio.create_task(drop(keys[i]))
                downkeys[i] = False

    await page.screencast.start(fps=5, on_frame=on_frame)
    while alreadystarted == False:
       await asyncio.sleep(0.5)
    await page.screencast.stop()
    await page.screencast.start(fps=20, on_frame=on_frame2)   
    while alreadystarted == True:
        await asyncio.sleep(0.5)
    await page.screencast.stop()

async def main():
    async with async_playwright() as playwright:
        await run(playwright)
asyncio.run(main())