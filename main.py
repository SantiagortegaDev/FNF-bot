import asyncio
from playwright.async_api import async_playwright, Playwright
from PIL import Image
import io
import cv2
import numpy
import time

alreadystarted=False
fast = 0
count = 0
async def run(playwright: Playwright):
    browser = await playwright.chromium.launch(headless=False)
    context = await browser.new_context(viewport={"width": 1259, "height": 742})
    page = await context.new_page()
    await page.goto("https://www.newgrounds.com/portal/view/770371")
    last_y = [None, None, None, None]
    last_t = [0, 0, 0, 0]
    downkeys = [False, False, False, False]
    column = [(690, 780), (805, 893), (921, 1008), (1035, 1123)]
    keys = ["ArrowLeft", "ArrowDown", "ArrowUp", "ArrowRight"]
    colorkeys = [((154, 120, 160), (166, 195, 230)), ((80, 120, 170), (98, 255, 255)), ((52, 215, 215), (64, 255, 255)), ((170, 120, 170), (180, 255, 255))]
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

    async def press(key, wait):
        await asyncio.sleep(wait)
        await page.keyboard.down(key)

    async def drop(key, wait):
        await asyncio.sleep(wait)
        await page.keyboard.up(key)

    async def on_frame2(frame):
        global fast, count
        now = frame["timestamp"] / 1000
        #print(time.time() * 1000 - frame["timestamp"])
        image = Image.open(io.BytesIO(frame["data"])).convert("RGB")
        image2 = numpy.array(image)
        ex = image.size[0] / 1259
        ey = image.size[1] / 742
        dark = image2[int(58 * ey):int(150 * ey), int(690 * ex):int(1123 * ex)]
        dark = cv2.cvtColor(dark, cv2.COLOR_RGB2HSV)
        dark = cv2.inRange(dark, (80, 0, 130), (120, 70, 200))
        if cv2.countNonZero(dark) < 2000:
            for i in range(4):
                if downkeys[i] == True:
                    await page.keyboard.up(keys[i])
                    downkeys[i] = False
            return
        for i in range(4):
            if colorkeys[i] == None:
                continue
            x1, x2 = column[i]
            radar = image2[int(150 * ey):int(260 * ey), int(x1 * ex):int(x2 * ex)]
            radar = cv2.cvtColor(radar, cv2.COLOR_RGB2HSV)
            color = cv2.inRange(radar, colorkeys[i][0], colorkeys[i][1])
            if i == 3:
                color = cv2.bitwise_or(color, cv2.inRange(radar, (0, 120, 170), (8, 255, 255)))

            rows = numpy.where((color > 0).sum(axis=1) > 10)[0]
            if len(rows) > 0:
                y = 150 + rows[0] / ey
                if last_y[i] != None and y < last_y[i] and last_y[i] - y < 60:
                    new = (last_y[i] - y) / (now - last_t[i])
                    if fast == 0:
                        fast = new
                    else:
                        fast = fast * 0.8 + new * 0.2
                last_y[i] = y
                last_t[i] = now
            else:
                last_y[i] = None

            if fast == 0:
                continue
            line = color[int((210 - 150) * ey):int((230 - 150) * ey)]
            pixels = cv2.countNonZero(line)
            wait = max(0, (210 - 58) / fast - (time.time() - now) - 0.04)
            if pixels > 300 and downkeys[i] == False:
                print("DOWN", keys[i], "vel", int(fast), "wait", round(wait, 3))
                asyncio.create_task(press(keys[i], wait))
                downkeys[i] = True
                count = count + 1
                section = image2[int(58 * ey):int(260 * ey), int(690 * ex):int(1123 * ex)]
                cv2.imwrite("notes/" + str(count) + "_" + keys[i] + "_" + str(pixels) + ".jpg", cv2.cvtColor(section, cv2.COLOR_RGB2BGR))
            if pixels <= 60 and downkeys[i] == True:
                asyncio.create_task(drop(keys[i], wait))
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