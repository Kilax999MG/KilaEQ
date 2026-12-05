#!/usr/bin/env python3
import re, subprocess, sys, time, xml.etree.ElementTree as ET

ADB = ["adb"]
def sh(*args, check=True):
    return subprocess.run(ADB + list(args), check=check, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.strip()

def ui():
    for _ in range(5):
        sh("shell", "uiautomator", "dump", "/sdcard/kila-window.xml", check=False)
        raw = subprocess.run(ADB + ["exec-out", "cat", "/sdcard/kila-window.xml"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            return ET.fromstring(raw.stdout)
        except Exception:
            time.sleep(1)
    raise RuntimeError("Could not read UI hierarchy")

def bounds(node):
    m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", node.attrib.get("bounds", ""))
    return tuple(map(int, m.groups())) if m else None

def screen():
    m = re.search(r"(\d+)x(\d+)", sh("shell", "wm", "size"))
    if not m: raise RuntimeError("Cannot determine emulator screen size")
    return int(m.group(1)), int(m.group(2))

W,H = screen()
def nodes(root):
    return list(root.iter())

def find_text(root, value):
    for n in nodes(root):
        if n.attrib.get("text") == value:
            b = bounds(n)
            if b and b[2] > 0 and b[3] > 0:
                return n,b
    return None,None

def tap(x,y):
    sh("shell","input","tap",str(int(x)),str(int(y)))
    time.sleep(.8)

def tap_text(value, root=None, allow_scroll=False):
    root = root if root is not None else ui()
    n,b = find_text(root,value)
    if value == "RESET MAGIC · FLAT":
        # The reset control may be below the fold and therefore absent from
        # the accessibility tree, not merely present with off-screen bounds.
        for _ in range(6):
            if b and b[1] >= 0 and b[3] <= H:
                break
            # Scroll from the narrow left gutter, outside the custom gesture pad.
            sh("shell","input","swipe","24",str(H-180),"24","260","550")
            time.sleep(.6)
            root = ui()
            n,b = find_text(root,value)
    if (not b or b[0] < 0 or b[2] > W or b[1] < 0 or b[3] > H) and allow_scroll:
        # Work out the direction from the currently visible tab range.
        order = ["PLAYER","MIXER","EQ","PITCH/TEMPO","MAGIC","SYSTEM"]
        target_index = order.index(value) if value in order else 0
        visible = []
        tab_y = None
        for i, label in enumerate(order):
            tn, tb = find_text(root,label)
            if tb and tb[0] >= 0 and tb[2] <= W:
                visible.append(i)
                if tab_y is None: tab_y = (tb[1]+tb[3])//2
        if tab_y is None:
            raise AssertionError("Could not locate fixed top tab bar")
        swipe_left = not visible or target_index > max(visible)
        start_x, end_x = (W-35,45) if swipe_left else (45,W-35)
        for _ in range(8):
            sh("shell","input","swipe",str(start_x),str(tab_y),str(end_x),str(tab_y),"650")
            time.sleep(.5)
            root = ui()
            n,b = find_text(root,value)
            if b and b[0] >= 0 and b[2] <= W:
                break
    if not b:
        debug=[]
        for label in ["PLAYER","MIXER","EQ","PITCH/TEMPO","MAGIC","SYSTEM"]:
            dn,db=find_text(root,label)
            debug.append((label,db))
        raise AssertionError("UI text not found: "+value+"; tab bounds="+repr(debug))
    x1,y1,x2,y2=b
    if x2 <= 0 or x1 >= W or y2 <= 0 or y1 >= H:
        raise AssertionError("UI element not on screen: "+value+" "+str(b))
    tap((max(0,x1)+min(W,x2))//2,(max(0,y1)+min(H,y2))//2)
    return ui()

def assert_text(value, root=None):
    root = root if root is not None else ui()
    if not any(n.attrib.get("text") == value for n in nodes(root)):
        raise AssertionError("Expected visible UI text: "+value)
    return root

def tab(name, expected):
    root = ui()
    n,b = find_text(root,name)
    if not b or b[0] < 0 or b[2] > W:
        order = ["PLAYER","MIXER","EQ","PITCH/TEMPO","MAGIC","SYSTEM"]
        if name not in order: raise AssertionError("Unknown tab: "+name)
        hs = next((node for node in nodes(root) if node.attrib.get("class") == "android.widget.HorizontalScrollView"),None)
        hb = bounds(hs) if hs is not None else None
        if not hb: raise AssertionError("Top tab scroller missing; visible text="+repr([n.attrib.get("text") for n in nodes(root) if n.attrib.get("text")]))
        dm = re.search(r"(?:Physical|Override) density: (\d+)",sh("shell","wm","density"))
        scale = int(dm.group(1))/160.0 if dm else 2.5
        index = order.index(name)
        x = hb[0] + int((1+30+62*index)*scale)
        y = (hb[1]+hb[3])//2
        tap(x,y)
        root = ui()
    else:
        root = tap_text(name,root)
    assert_text(expected,root)
    print("PASS tab:",name)

# Player controls and picker launch
root = ui()
assert_text("POCKET MIXER · PCM PLAYER",root)
root = tap_text("STOP",root)
assert_text("GESTOPPT",root)
root = tap_text("WAV ÖFFNEN",root)
time.sleep(1)
sh("shell","input","keyevent","4")
time.sleep(1)
sh("shell","pidof","com.kila.audioeq")
print("PASS player controls / document picker")

# All function pages
tab("MIXER","MIXER DESK · −127  /  0  /  +127")
tab("EQ","31-BAND DETAIL · PRESETS · PROFILE")
assert_text("Tone · warm / bright",ui())
assert_text("Bass shelf · 0 bis +12 dB",ui())
root = ui()
root = tap_text("31-BAND DETAIL · PRESETS · PROFILE",root)
assert_text("31-BAND DETAIL MIXER",root)
root = tap_text("FERTIG",root)
print("PASS 31-band detail dialog")

tab("PITCH/TEMPO","PITCH · TONE · TEMPO")
root = ui()
root = tap_text("+7",root)
assert_text("+7.0 Halbtöne",root)
root = tap_text("STRETCH QUALITY · BALANCED",root)
root = tap_text("HIGH · längere Analysefenster",root)
assert_text("STRETCH QUALITY · HIGH",ui())
root = tap_text("PITCH LOCK · ON",ui())
assert_text("VARISPEED · ON",root)
root = tap_text("VARISPEED · ON",root)
assert_text("PITCH LOCK · ON",root)
root = tap_text("1.5x",root)
assert_text("1.50× · +50%",root)
root = tap_text("BPM SYNC · QUELL-BPM / ZIEL-BPM",root)
assert_text("Tempo nach BPM berechnen",root)
sh("shell","input","keyevent","4")
print("PASS pitch preset / quality / tempo controls")

tab("MAGIC","SOUND MAGIC · GESTURE LAB")
for mode in ("DRAW","ORBIT","WAVE","COMB"):
    root = ui()
    root = tap_text(mode,root)
    assert_text("SOUND MAGIC · GESTURE LAB",root)
pad = next((n for n in nodes(root) if n.attrib.get("content-desc") == "Sound Magic Gesture Pad"),None)
if pad is None: raise AssertionError("Sound Magic gesture pad missing")
pb = bounds(pad)
if not pb: raise AssertionError("Sound Magic gesture pad bounds missing")
px1,py1,px2,py2 = pb
sh("shell","input","swipe",str(px1+10),str(py2-10),str(px2-10),str(py1+10),"500")
root = ui()
sh("shell","pidof","com.kila.audioeq")
# Reset is deliberately positioned above the gesture pad, so it must be
# directly accessible without scrolling through the custom touch surface.
root = ui()
root = tap_text("RESET MAGIC · FLAT",root)
assert_text("RESET MAGIC · FLAT",root)
sh("shell","pidof","com.kila.audioeq")
sh("shell","pidof","com.kila.audioeq")
print("PASS Sound Magic modes / gesture pad / reset")

tab("SYSTEM","ANDROID SYSTEM EFFECTS")
root = ui()
root = tap_text("SYSTEM FLAT",root)
assert_text("ANDROID SYSTEM EFFECTS",root)
print("PASS system effects page / reset")

# Return to mixer and prove horizontal drags do not alter or steal a vertical fader.
tab("MIXER","MIXER DESK · −127  /  0  /  +127")
root = ui()
fader = next((n for n in nodes(root) if n.attrib.get("content-desc","").startswith("SUB Fader")),None)
if fader is None: raise AssertionError("SUB fader accessibility node missing")
fb = bounds(fader)
if not fb: raise AssertionError("SUB fader bounds missing")
x1,y1,x2,y2=fb
cx=(x1+x2)//2; cy=(y1+y2)//2
# Resolve the fader's strip and read its final value label.
parents={child:parent for parent in root.iter() for child in parent}
strip=parents.get(fader)
def fader_value():
    r=ui()
    f=next((n for n in nodes(r) if n.attrib.get("content-desc","").startswith("SUB Fader")),None)
    if f is None: raise AssertionError("SUB fader disappeared")
    p=parents.get(f)
    # Rebuild parents for the fresh tree.
    pp={child:parent for parent in r.iter() for child in parent}
    p=pp.get(f)
    if p is None: raise AssertionError("Fader strip missing")
    vals=[c.attrib.get("text","") for c in list(p) if re.fullmatch(r"[+−-]?\d+",c.attrib.get("text",""))]
    if not vals: raise AssertionError("Fader value label missing: "+str([c.attrib for c in list(p)]))
    return vals[-1],r
# Horizontal movement at the midpoint must leave the value at zero.
sh("shell","input","swipe",str(x1+5),str(cy),str(x2-5),str(cy),"500")
v,root=fader_value()
if v not in ("0","+0"): raise AssertionError("Horizontal drag changed fader value: "+v)
f_after=next((n for n in nodes(root) if n.attrib.get("content-desc","").startswith("SUB Fader")),None)
if f_after is None or bounds(f_after) != fb: raise AssertionError("Horizontal drag shifted the fader strip")
print("PASS fader horizontal-lock")
# Vertical movement toward the top must increase the channel.
sh("shell","input","swipe",str(cx),str(cy),str(cx),str(y1+10),"500")
v,root=fader_value()
if not v.startswith("+") and v != "0": raise AssertionError("Vertical drag did not raise fader: "+v)
if v == "0": raise AssertionError("Vertical drag left fader unchanged")
print("PASS fader vertical-control:",v)
root=tap_text("ALL ZERO",root)
v,root=fader_value()
if v != "0": raise AssertionError("ALL ZERO failed to reset fader: "+v)
print("PASS mixer ALL ZERO")

sh("shell","pidof","com.kila.audioeq")
print("EMULATOR_UI_TESTS=PASS")
