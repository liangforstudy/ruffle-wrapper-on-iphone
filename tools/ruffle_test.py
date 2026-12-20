"""Drive a SWF in Ruffle (headless Chrome + Playwright) with timed steps.

Usage: python3 ruffle_test.py GAME.swf DAY STEP [STEP ...]
Steps:  w<sec> wait | c<x>,<y> click | k<Key>[:sec] hold key | t<text> type
        s<name> screenshot shot_<name>.png | e<js> evaluate JS (P = Ruffle player)
Serves this folder plus the SWF on 127.0.0.1. DAY is passed as the rtDay FlashVar (dev builds).

13 More Days in Hell (640x360 stage), v4 + Days 7-13 dev build. The page passes rtStart=menu,
so the game skips PLAY and the splashes and opens on the language picker:
  w12 c600,22 w3 c300,63 w2 c300,63 w5 c320,102 w4 c320,96 tTester w1 c416,316 w8 c512,17 w12 w4 c320,180 w2
  = close Ruffle's hardware-acceleration notice (headless Chrome only), English, New Game, name, OK,
    close Controls Setup, click to play. You are now on the dev build's start day (rtDay, default 7).
Then e.g.: 'eP.rtState()'  'eP.rtQuest()'  'eP.rtGo(24,5)'  s1
Portal tiles: Day 7 (36,21)  12 normal (24,5)  12 secret (8,8)  13 (4,52).
Run one browser at a time on a 2-core machine; timed clicks miss when the CPU is busy.
"""
import sys, time, threading, functools, os, shutil, http.server, socketserver
from playwright.sync_api import sync_playwright

swf, day, steps = sys.argv[1], sys.argv[2], sys.argv[3:]
here = os.path.dirname(os.path.abspath(__file__))
shutil.copy(swf, os.path.join(here, 'game.swf'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
port = 8700 + int(day)
srv = socketserver.TCPServer(('127.0.0.1', port), functools.partial(Q, directory=here))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    chrome = shutil.which('google-chrome') or shutil.which('chromium')
    b = pw.chromium.launch(executable_path=chrome, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required',
                                                          '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 640, 'height': 360})
    pg.on('pageerror', lambda e: print('PAGEERR', e))
    pg.goto('http://127.0.0.1:%d/ruffle-test-page.html?day=%s' % (port, day))
    for s in steps:
        if s[0] == 'w': time.sleep(float(s[1:]))
        elif s[0] == 'c': x, y = map(int, s[1:].split(',')); pg.mouse.click(x, y)
        elif s[0] == 'k':
            k, _, t = s[1:].partition(':'); pg.keyboard.down(k); time.sleep(float(t or 0.2)); pg.keyboard.up(k)
        elif s[0] == 't': pg.keyboard.type(s[1:])
        elif s[0] == 's': pg.screenshot(path='shot_%s.png' % s[1:])
        elif s[0] == 'e':
            try: print('EVAL', s[1:], '=>', pg.evaluate(s[1:]))
            except Exception as ex: print('EVALERR', s[1:], ex)
    b.close()
srv.shutdown()
