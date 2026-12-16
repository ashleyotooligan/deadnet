"""One browser test that follows a story across the terminal, also on small screens."""
from argparse import ArgumentParser
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = ArgumentParser()
    parser.add_argument("--chromium")
    args = parser.parse_args()
    faults = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium, args=["--disable-gpu"])
        for width in (1440, 960, 390, 320):
            page = browser.new_page(viewport={"width": width, "height": 820}, offline=True)
            page.on("pageerror", lambda e: faults.append(str(e)))
            page.on("request", lambda r: faults.append(r.url) if r.url.startswith("http") else None)
            page.goto((ROOT/"Deadnet.html").as_uri())
            page.evaluate("document.fonts.ready")

            def state(name):
                result = page.evaluate("""() => ({
                  page: Math.max(0, document.documentElement.scrollWidth - innerWidth),
                  boxes: [...document.querySelectorAll('.screen,.portrait,.nav,.paper,.duplex,.tree,.choice')]
                    .filter(x=>x.scrollWidth>x.clientWidth+3).map(x=>[x.className,x.scrollWidth-x.clientWidth])
                })""")
                if result["page"] or result["boxes"]:
                    faults.append((width, name, result))

            def click(key):
                page.locator('[data-click="'+key+'"]').first.click(timeout=4000)
                state(key)

            state("start")
            assert page.locator("h1").inner_text() == "The Exchange"
            for room in ("booths", "sump", "stacks", "press", "roof"):
                click("room:"+room)
            click("nav:Map")
            assert page.locator(".tile").count() == 6
            click("nav:Robots")
            click("person:moss")
            assert page.locator(".msg").count() == 30
            click("jump:54")
            click("trail:54")
            assert page.locator(".tree .node").count() == 7
            click("nav:Pages")
            for entry in ("7","15","23","31","47"):
                click("page:"+entry)
            click("page:39")
            assert "RINGBACK" in page.locator(".paper").inner_text()
            click("trail:39")
            click("nav:Wire")
            assert "RINGBACK" in page.locator(".reply").inner_text()
            click("nav:Index")
            page.locator("#q").fill("ringback")
            assert page.locator("#results .entry").count() == 3
            page.locator("#q").fill("nomatch")
            assert page.locator("#results .msg").count() == 0
            click("clear")
            click("nav:Lab")
            assert page.locator(".single b").all_inner_texts() == ["nerk"] * 6
            click("seed:1")
            assert "18" in page.locator(".labnav").inner_text()
            click("nav:Archive")
            click("end")
            assert "054" in page.locator(".tick").inner_text()
            click("home")
            click("prev")
            click("nav:Wire")
            assert "Mostly you." in page.locator(".reply").inner_text()
            click("speed")
            click("speed")
            click("play")
            page.locator(".tick", has_text="007").wait_for(timeout=3500)
            click("play")
            assert not page.evaluate("Boolean(timer)")
            page.locator("input").fill("38")
            assert "038" in page.locator(".tick").inner_text()
            print(f"{width} px: navigation, reply pairing, playback and seek OK")
            page.close()
        browser.close()
    if faults:
        raise SystemExit(f"Failures: {faults}")


if __name__ == "__main__":
    main()
