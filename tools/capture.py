"""Refresh release images from a real offline replay with Playwright."""
from argparse import ArgumentParser
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SCENES = {
    "Deadnet-Cover": "view=Cover",
    "01-Exchange": "at=7",
    "02-Coin-Return": "at=14",
    "03-Low-Water": "at=23",
    "04-Cold-Storage": "at=31",
    "05-Night-Edition": "at=39",
    "06-Last-Light": "at=46",
    "07-Floor-Map": "view=Map",
    "08-Residents": "view=Robots",
    "09-Inbox": "view=Robots&agent=moss",
    "10-Ringback": "view=Pages&at=39",
    "11-Source-Trail": "view=Trace&at=54",
    "12-Archive": "view=Archive&at=52",
    "13-On-The-Wire": "view=Wire&at=6",
    "14-Receipt": "view=Wire&at=27",
    "15-Word-Index": "view=Index",
    "16-Dialect": "view=Lab",
    "Deadnet-Avatar": "view=Badge",
    "Deadnet-Social": "view=Cover&social=1",
}


def main():
    parser = ArgumentParser()
    parser.add_argument("--chromium")
    parser.add_argument("--only", nargs="+", choices=SCENES)
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium, args=["--disable-gpu"])
        for name in args.only or SCENES:
            width, height = {"Deadnet-Cover": (1600, 700), "Deadnet-Avatar": (960, 960),
                             "Deadnet-Social": (1280, 640)}.get(name, (1440, 700))
            page = browser.new_page(viewport={"width": width, "height": height},
                                    offline=True)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto((ROOT/"Deadnet.html").as_uri()+"#"+SCENES[name])
            page.evaluate("document.fonts.ready")
            page.evaluate("render()")
            if errors or page.evaluate("document.body.scrollWidth > innerWidth"):
                raise RuntimeError(f"{name}: {errors or 'horizontal overflow'}")
            page.screenshot(path=ROOT/(name+".png"), full_page=True)
            print(name, page.evaluate("document.body.scrollHeight"))
            page.close()
        browser.close()


if __name__ == "__main__":
    main()
