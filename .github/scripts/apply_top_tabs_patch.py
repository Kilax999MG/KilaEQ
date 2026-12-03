# Trigger Kila EQ 2.1.6 tabbed interface build
from pathlib import Path

p=Path("kila_latest/reconstructed_project/app/src/main/java/com/kila/audioeq/MainActivity.java")
s=p.read_text(encoding="utf-8")

def rep(old,new,label):
    global s
    if old not in s:
        raise SystemExit("Missing tab integration context: "+label)
    s=s.replace(old,new,1)

rep("    private boolean restoring=false;",
'''    private boolean restoring=false;
    private LinearLayout[] tabPages;
    private Button[] tabButtons;
    private int activeTab=0;
    private View magicPadView;
    private boolean magicGestureActive=false;
    private static final String[] TAB_NAMES={"PLAYER","MIXER","EQ","PITCH/TEMPO","MAGIC","SYSTEM"};''',
"tab state")

rep('''private void buildUi(){ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);scroll.setBackgroundColor(BG);root=new LinearLayout(this);root.setOrientation(1);root.setPadding(18,16,18,28);scroll.addView(root);setContentView(scroll);''',
'''private void buildUi(){LinearLayout appRoot=new LinearLayout(this);appRoot.setOrientation(1);appRoot.setBackgroundColor(BG);appRoot.setPadding(18,16,18,12);root=appRoot;setContentView(appRoot);''',
"fixed app root")

rep('''routeStatus.setPadding(0,0,0,10);root.addView(routeStatus);''',
'''routeStatus.setPadding(0,0,0,10);root.addView(routeStatus);
        HorizontalScrollView tabScroll=new HorizontalScrollView(this);tabScroll.setHorizontalScrollBarEnabled(false);LinearLayout tabRow=new LinearLayout(this);tabRow.setOrientation(0);tabRow.setGravity(Gravity.CENTER_VERTICAL);tabButtons=new Button[TAB_NAMES.length];tabPages=new LinearLayout[TAB_NAMES.length];
        for(int i=0;i<TAB_NAMES.length;i++){final int index=i;Button b=button(TAB_NAMES[i],()->showTab(index));b.setTextSize(8);b.setPadding(dp(1),0,dp(1),0);b.setMinWidth(dp(54));b.setMinimumHeight(dp(44));LinearLayout.LayoutParams bp=new LinearLayout.LayoutParams(dp(60),dp(46));bp.leftMargin=dp(1);bp.rightMargin=dp(1);tabRow.addView(b,bp);tabButtons[i]=b;}
        tabScroll.addView(tabRow);root.addView(tabScroll,new LinearLayout.LayoutParams(-1,dp(50)));
        FrameLayout pageFrame=new FrameLayout(this);ScrollView pageScroll=new ScrollView(this){@Override public boolean onInterceptTouchEvent(android.view.MotionEvent ev){if(activeTab==4&&magicPadView!=null){int[] loc=new int[2];magicPadView.getLocationOnScreen(loc);int action=ev.getActionMasked();if(action==android.view.MotionEvent.ACTION_DOWN){float x=ev.getRawX(),y=ev.getRawY();magicGestureActive=x>=loc[0]&&x<=loc[0]+magicPadView.getWidth()&&y>=loc[1]&&y<=loc[1]+magicPadView.getHeight();}if(magicGestureActive){if(action==android.view.MotionEvent.ACTION_UP||action==android.view.MotionEvent.ACTION_CANCEL)magicGestureActive=false;return false;}}return super.onInterceptTouchEvent(ev);}};pageScroll.setFillViewport(false);pageScroll.setBackgroundColor(BG);pageScroll.addView(pageFrame,new ScrollView.LayoutParams(-1,-2));appRoot.addView(pageScroll,new LinearLayout.LayoutParams(-1,0,1));
        for(int i=0;i<TAB_NAMES.length;i++){LinearLayout page=new LinearLayout(this);page.setOrientation(1);page.setPadding(0,dp(8),0,dp(24));page.setVisibility(i==0?View.VISIBLE:View.GONE);pageFrame.addView(page,new FrameLayout.LayoutParams(-1,-2));tabPages[i]=page;}
        root=tabPages[0];''',
"tab bar and pages")

rep('''        title("MIXER DESK · −127  /  0  /  +127");''',
'''        root=tabPages[1];
        title("MIXER DESK · −127  /  0  /  +127");''',
"mixer tab")

rep('''        masterBar=new SeekBar(this);masterBar.setMax(150);''',
'''        root=tabPages[2];
        masterBar=new SeekBar(this);masterBar.setMax(150);''',
"eq tab")

rep('''        title("PITCH · TONE · TEMPO");''',
'''        root=tabPages[3];
        title("PITCH · TONE · TEMPO");''',
"pitch tab")

rep('''        title("ANDROID SYSTEM EFFECTS");''',
'''        root=tabPages[5];
        title("ANDROID SYSTEM EFFECTS");''',
"system page")

rep('''        title("SOUND MAGIC · GESTURE LAB");''',
'''        root=tabPages[4];
        title("SOUND MAGIC · GESTURE LAB");''',
"magic tab")

# Tone and bass controls belong to the EQ tab, not the pitch/tempo page.
rep('''        toneBar=addSlider(fx,"Tone · warm / bright",0,240,120,v->{dsp.setTone((v-120)/10.0);prefs.edit().putInt("tone",v).apply();applySystemMix();});
        bassBar=addSlider(fx,"Bass shelf · 0 bis +12 dB",0,120,0,v->{dsp.setBass(v/10.0);prefs.edit().putInt("pcm_bass",v).apply();applySystemMix();});''',
'''        root=tabPages[2];title("TONE · BASS");LinearLayout tonePanel=panel();
        toneBar=addSlider(tonePanel,"Tone · warm / bright",0,240,120,v->{dsp.setTone((v-120)/10.0);prefs.edit().putInt("tone",v).apply();applySystemMix();});
        bassBar=addSlider(tonePanel,"Bass shelf · 0 bis +12 dB",0,120,0,v->{dsp.setBass(v/10.0);prefs.edit().putInt("pcm_bass",v).apply();applySystemMix();});
        root=tabPages[3];''',
"move tone and bass to EQ tab")

# Add tab switching and visual selected state.
methods=r'''
    private void showTab(int index){
        if(tabPages==null||index<0||index>=tabPages.length)return;
        activeTab=index;
        for(int i=0;i<tabPages.length;i++){
            tabPages[i].setVisibility(i==index?View.VISIBLE:View.GONE);
            if(tabButtons!=null&&tabButtons[i]!=null){
                boolean selected=i==index;
                tabButtons[i].setTextColor(selected?Color.WHITE:CYAN);
                tabButtons[i].setBackground(shape(selected?0xFF245057:0xFF1A2225,dp(12)));
                tabButtons[i].setTypeface(Typeface.DEFAULT,selected?Typeface.BOLD:Typeface.NORMAL);
            }
        }
    }
'''
rep('''    @Override protected void onResume(){super.onResume();updateRouteStatus();}''',
     methods+'''    @Override protected void onResume(){super.onResume();updateRouteStatus();}''',
     "tab switch method")

# Keep the selected tab visible and start on the Player tab.
rep('''magicFooter.setPadding(0,dp(8),0,0);magic.addView(magicFooter);
    }''',
'''magicFooter.setPadding(0,dp(8),0,0);magic.addView(magicFooter);
        showTab(0);
    }''',
"initial tab selection")

# Version 2.1.6 / code 9.
gpath=Path("kila_latest/reconstructed_project/app/build.gradle")
g=gpath.read_text(encoding="utf-8")
g=g.replace("versionCode 8","versionCode 9").replace("versionName '2.1.5'","versionName '2.1.6'")
if "versionName '2.1.6'" not in g:
    raise SystemExit("Could not bump Android version to 2.1.6")
gpath.write_text(g,encoding="utf-8")
p.write_text(s,encoding="utf-8")
print("Applied fixed top tabs for PLAYER / MIXER / EQ / PITCH-TEMPO / MAGIC / SYSTEM")
