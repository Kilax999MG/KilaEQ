from pathlib import Path
root=Path('kila_latest/reconstructed_project/app/src/main/java/com/kila/audioeq')
main=root/'MainActivity.java'
s=main.read_text(encoding='utf-8')
def rep(old,new,label):
    global s
    if old not in s: raise SystemExit('Missing context: '+label)
    s=s.replace(old,new,1)

# Spacious, thumb-friendly sliders throughout the app.
rep('private GradientDrawable shape(int color,int radius){',
    'private int dp(float v){return (int)(v*getResources().getDisplayMetrics().density+0.5f);}\n    private GradientDrawable shape(int color,int radius){',
    'dp helper')
old='''private SeekBar addSlider(LinearLayout p,String label,int min,int max,int value,IntChange change){TextView t=text(label,11,Color.WHITE,true);p.addView(t);SeekBar s=new SeekBar(this);s.setMax(max-min);s.setProgress(value-min);s.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){public void onProgressChanged(SeekBar b,int v,boolean user){if(user&&!restoring)change.on(v+min);}public void onStartTrackingTouch(SeekBar b){}public void onStopTrackingTouch(SeekBar b){}});p.addView(s);return s;}'''
new='''private SeekBar addSlider(LinearLayout p,String label,int min,int max,int value,IntChange change){TextView t=text(label,12,Color.WHITE,true);LinearLayout.LayoutParams tlp=new LinearLayout.LayoutParams(-1,-2);tlp.topMargin=dp(10);tlp.bottomMargin=dp(3);p.addView(t,tlp);SeekBar s=new SeekBar(this);s.setMax(max-min);s.setProgress(value-min);s.setMinimumHeight(dp(48));s.setPadding(dp(8),dp(10),dp(8),dp(10));s.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){public void onProgressChanged(SeekBar b,int v,boolean user){if(user&&!restoring)change.on(v+min);}public void onStartTrackingTouch(SeekBar b){}public void onStopTrackingTouch(SeekBar b){}});LinearLayout.LayoutParams slp=new LinearLayout.LayoutParams(-1,dp(54));slp.topMargin=dp(2);slp.bottomMargin=dp(8);p.addView(s,slp);return s;}'''
rep(old,new,'spaced slider helper')
# Increase spacing for the dense 31-band and system EQ strips as well.
rep('SeekBar s=new SeekBar(this);s.setMax(360);s.setProgress(240);row.addView(s,new LinearLayout.LayoutParams(0,-2,1));',
    'SeekBar s=new SeekBar(this);s.setMax(360);s.setProgress(240);s.setMinimumHeight(dp(48));s.setPadding(dp(6),dp(8),dp(6),dp(8));LinearLayout.LayoutParams eqSeekLp=new LinearLayout.LayoutParams(0,dp(52),1);eqSeekLp.leftMargin=dp(6);eqSeekLp.rightMargin=dp(6);row.addView(s,eqSeekLp);',
    '31 band touch spacing')
rep('row.setGravity(Gravity.CENTER_VERTICAL);String f=',
    'row.setGravity(Gravity.CENTER_VERTICAL);row.setMinimumHeight(dp(58));String f=',
    '31 band row height')

# Put the sound laboratory at the very bottom of the screen.
anchor='sys.addView(note);\n    }'
magic='''sys.addView(note);
        title("SOUND MAGIC · GESTURE LAB");LinearLayout magic=panel();
        TextView magicHint=text("Mit dem Finger Klangformen zeichnen. Jeder Strich schreibt eine neue 31-Band-Kurve in den Pocket-Mixer.",11,MUTED,false);magicHint.setPadding(0,0,0,dp(8));magic.addView(magicHint);
        LinearLayout magicModes=new LinearLayout(this);final SoundMagicPad magicPad=new SoundMagicPad(this);
        String[] modeNames={"DRAW","ORBIT","WAVE","COMB"};for(int mi=0;mi<modeNames.length;mi++){final int mode=mi;magicModes.addView(button(modeNames[mi],()->magicPad.setMode(mode)),new LinearLayout.LayoutParams(0,-2,1));}magic.addView(magicModes);
        magicPad.setMinimumHeight(dp(220));LinearLayout.LayoutParams magicPadLp=new LinearLayout.LayoutParams(-1,dp(230));magicPadLp.topMargin=dp(10);magic.addView(magicPad,magicPadLp);
        magic.addView(button("RESET MAGIC · FLAT",()->magicPad.resetCurve()));
        TextView magicFooter=text("DRAW = freie EQ-Linie · ORBIT = wandernde Resonanz · WAVE = Wellenform · COMB = Kammfilter-Sound",10,MUTED,false);magicFooter.setPadding(0,dp(8),0,0);magic.addView(magicFooter);
    }'''
rep(anchor,magic,'sound magic panel')

# Touch gesture engine: updates real 31-band DSP and persisted controls.
class_code=r'''
    private final class SoundMagicPad extends View {
        private final android.graphics.Paint paint=new android.graphics.Paint(3);
        private final android.graphics.Path trace=new android.graphics.Path();
        private final float density=getResources().getDisplayMetrics().density;
        private float lastX,lastY;
        private int mode=0;
        private double[] base=dsp.getBands();
        private double[] curve=dsp.getBands();
        private final String[] names={"DRAW","ORBIT","WAVE","COMB"};
        SoundMagicPad(Context context){super(context);setLayerType(View.LAYER_TYPE_SOFTWARE,null);setContentDescription("Sound Magic Gesture Pad");}
        void setMode(int m){mode=Math.max(0,Math.min(3,m));invalidate();Toast.makeText(MainActivity.this,"MAGIC · "+names[mode],Toast.LENGTH_SHORT).show();}
        void resetCurve(){base=new double[PcmDspEngine.BAND_COUNT];curve=base.clone();writeCurve();trace.reset();invalidate();}
        @Override protected void onDraw(android.graphics.Canvas c){super.onDraw(c);float w=getWidth(),h=getHeight();paint.setStyle(android.graphics.Paint.Style.FILL);paint.setColor(0xFF0D1518);c.drawRoundRect(0,0,w,h,dp(14),dp(14),paint);
            paint.setStyle(android.graphics.Paint.Style.STROKE);paint.setStrokeWidth(dp(1));paint.setColor(0xFF304347);
            for(int i=1;i<4;i++)c.drawLine(0,h*i/4f,w,h*i/4f,paint);
            for(int i=1;i<8;i++)c.drawLine(w*i/8f,0,w*i/8f,h,paint);
            paint.setColor(0xFF668087);c.drawLine(0,h/2,w,h/2,paint);
            paint.setColor(CYAN);paint.setStrokeWidth(dp(2.5f));paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);paint.setStyle(android.graphics.Paint.Style.STROKE);
            android.graphics.Path p=new android.graphics.Path();for(int i=0;i<curve.length;i++){float x=(float)i/(curve.length-1)*w;float y=(float)(h/2-curve[i]/24.0*h);if(i==0)p.moveTo(x,y);else p.lineTo(x,y);}c.drawPath(p,paint);
            paint.setColor(0xAAFFFFFF);paint.setStrokeWidth(dp(2));c.drawPath(trace,paint);
            paint.setStyle(android.graphics.Paint.Style.FILL);paint.setTextSize(dp(10));paint.setColor(0xFF9BAAAD);c.drawText("20 Hz",dp(8),h-dp(8),paint);c.drawText("20 kHz",w-dp(52),h-dp(8),paint);c.drawText(names[mode],dp(8),dp(16),paint);
        }
        @Override public boolean onTouchEvent(android.view.MotionEvent e){
            int action=e.getActionMasked();
            // Lock every ancestor container for the full stroke, including the outer page ScrollView.
            if(action==android.view.MotionEvent.ACTION_DOWN||action==android.view.MotionEvent.ACTION_MOVE)disallowParentIntercept(true);
            if(action==android.view.MotionEvent.ACTION_UP||action==android.view.MotionEvent.ACTION_CANCEL)disallowParentIntercept(false);
            float x=Math.max(0,Math.min(getWidth(),e.getX())),y=Math.max(0,Math.min(getHeight(),e.getY()));
            if(action==android.view.MotionEvent.ACTION_DOWN){base=dsp.getBands();curve=base.clone();trace.reset();trace.moveTo(x,y);lastX=x;lastY=y;applyGesture(x,y);invalidate();return true;}
            if(action==android.view.MotionEvent.ACTION_MOVE){trace.quadTo(lastX,lastY,(lastX+x)/2,(lastY+y)/2);lastX=x;lastY=y;applyGesture(x,y);invalidate();return true;}
            if(action==android.view.MotionEvent.ACTION_UP){trace.lineTo(x,y);applyGesture(x,y);writeCurve();invalidate();performClick();return true;}
            return true;
        }
        @Override public boolean performClick(){super.performClick();return true;}
        private void applyGesture(float x,float y){int n=curve.length;double pos=x/Math.max(1,getWidth())*(n-1);double amp=(.5-y/Math.max(1,getHeight()))*24.0;
            if(mode==0){for(int i=0;i<n;i++){double d=(i-pos)/1.7;double weight=Math.exp(-.5*d*d);curve[i]=clamp(base[i]*(1-weight)+amp*weight);}}
            else if(mode==1){for(int i=0;i<n;i++){double d=(i-pos)/3.2;double weight=Math.exp(-.5*d*d);curve[i]=clamp(base[i]+amp*weight);}}
            else if(mode==2){double a=Math.abs(amp);for(int i=0;i<n;i++){double wave=Math.sin((i/(double)(n-1))*Math.PI*8+pos*.55);curve[i]=clamp(base[i]+wave*a);}}
            else {double a=Math.abs(amp);for(int i=0;i<n;i++){double comb=(i%2==0?1:-1)*a;curve[i]=clamp(base[i]+comb);}}
            writeCurve();
        }
        private void disallowParentIntercept(boolean disallow){android.view.ViewParent parent=getParent();for(int depth=0;depth<8&&parent!=null;depth++){parent.requestDisallowInterceptTouchEvent(disallow);parent=parent.getParent();}}
        private double clamp(double v){return Math.max(-24,Math.min(12,v));}
        private void writeCurve(){restoring=true;for(int i=0;i<curve.length;i++){dsp.setBand(i,curve[i]);int v=(int)Math.round(curve[i]*10+240);if(pcmSliders[i]!=null)pcmSliders[i].setProgress(Math.max(0,Math.min(360,v)));prefs.edit().putInt("pcm_band_"+i,Math.max(0,Math.min(360,v))).apply();}restoring=false;}
    }
'''
rep('    private void updateRouteStatus(){',class_code+'\n    private void updateRouteStatus(){','insert magic view class')

main.write_text(s,encoding='utf-8')
# Bump version.
build=Path('kila_latest/reconstructed_project/app/build.gradle')
g=build.read_text(encoding='utf-8')
g=g.replace('versionCode 6','versionCode 7').replace("versionName '2.1.3'","versionName '2.1.4'")
build.write_text(g,encoding='utf-8')
print('Applied Kila EQ 2.1.4 Sound Magic + spacious controls patch')
