# Keep mixer fader gestures strictly vertical and prevent parent scroll interception.
from pathlib import Path
main=Path("kila_latest/reconstructed_project/app/src/main/java/com/kila/audioeq/MainActivity.java")
s=main.read_text(encoding="utf-8")
old='''        @Override public boolean onTouchEvent(android.view.MotionEvent e){if(e.getAction()==android.view.MotionEvent.ACTION_DOWN||e.getAction()==android.view.MotionEvent.ACTION_MOVE){update(e.getY());return true;}if(e.getAction()==android.view.MotionEvent.ACTION_UP){update(e.getY());performClick();return true;}return true;}'''
new='''        @Override public boolean onTouchEvent(android.view.MotionEvent e){
            int action=e.getActionMasked();
            // The fader owns the complete gesture. HorizontalScrollView and outer
            // scrolling containers must never steal a drag that began on its thumb.
            if(action==android.view.MotionEvent.ACTION_DOWN){
                getParent().requestDisallowInterceptTouchEvent(true);
                update(e.getY());
                return true;
            }
            if(action==android.view.MotionEvent.ACTION_MOVE){
                getParent().requestDisallowInterceptTouchEvent(true);
                update(e.getY());
                return true;
            }
            if(action==android.view.MotionEvent.ACTION_UP){
                update(e.getY());
                getParent().requestDisallowInterceptTouchEvent(false);
                performClick();
                return true;
            }
            if(action==android.view.MotionEvent.ACTION_CANCEL){
                getParent().requestDisallowInterceptTouchEvent(false);
                return true;
            }
            return true;
        }'''
if old not in s: raise SystemExit("MixerFader touch handler context missing")
s=s.replace(old,new,1)
main.write_text(s,encoding="utf-8")
build=Path("kila_latest/reconstructed_project/app/build.gradle")
g=build.read_text(encoding="utf-8")
g=g.replace("versionCode 9","versionCode 10").replace("versionName '2.1.6'","versionName '2.1.7'")
if "versionName '2.1.7'" not in g: raise SystemExit("Version bump failed")
build.write_text(g,encoding="utf-8")
print("Mixer fader now captures touch gesture; version 2.1.7")
