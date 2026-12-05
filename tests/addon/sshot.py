exec(open("holtest.py").read().split('call(S.kindBtns[1], "Click"); pump(2); errs("hol toggle")')[0])
import render
render.draw(L, M.frames, S, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "settings_new.png"))
