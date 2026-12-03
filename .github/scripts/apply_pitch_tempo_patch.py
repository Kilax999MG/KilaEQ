from pathlib import Path
root=Path('kila_latest/reconstructed_project/app/src/main/java/com/kila/audioeq')
main=root/'MainActivity.java'
s=main.read_text(encoding='utf-8')
def rep(old,new,label):
 global s
 if old not in s: raise SystemExit('Missing context: '+label)
 s=s.replace(old,new,1)
rep('private SeekBar pitchBar,tempoBar,toneBar,bassBar,masterBar,systemBassBar; private double pitchSemitones,tempoPercent;\n    private boolean restoring=false;',
'''private SeekBar pitchBar,tempoBar,toneBar,bassBar,masterBar,systemBassBar; private double pitchSemitones,tempoPercent;
    private TextView pitchValue,tempoValue; private Button pitchModeButton,qualityButton;
    private boolean preservePitch=true; private int stretchQuality=1;
    private boolean restoring=false;''','fields')
rep('controls.addView(button("PLAY",()->playWav()),new LinearLayout.LayoutParams(0,-2,1));',
    'controls.addView(button("RENDER + PLAY",()->playWav()),new LinearLayout.LayoutParams(0,-2,1));','play button')
old='''title("PITCH · TONE · TEMPO");LinearLayout fx=panel();pitchBar=addSlider(fx,"Pitch · −12 bis +12 semitones",0,240,120,v->{pitchSemitones=(v-120)/10.0;prefs.edit().putInt("pitch",v).apply();});toneBar=addSlider(fx,"Tone · warm / bright",0,240,120,v->{dsp.setTone((v-120)/10.0);prefs.edit().putInt("tone",v).apply();applySystemMix();});tempoBar=addSlider(fx,"Tempo · −50% bis +100%",0,150,50,v->{tempoPercent=v-50;prefs.edit().putInt("tempo",v).apply();});bassBar=addSlider(fx,"Bass shelf · 0 bis +12 dB",0,120,0,v->{dsp.setBass(v/10.0);prefs.edit().putInt("pcm_bass",v).apply();applySystemMix();});TextView hint=text("Pitch und Tempo: WAV-only. Tone, EQ, Bass und Master-Boost werden zusätzlich in den globalen Android-Mix gespiegelt, sofern das Gerät es zulässt.",10,MUTED,false);hint.setPadding(0,8,0,0);fx.addView(hint);'''
new='''title("PITCH · TONE · TEMPO");LinearLayout fx=panel();
        pitchBar=addSlider(fx,"Pitch Shift · −12 bis +12 Halbtöne",0,240,120,v->{pitchSemitones=(v-120)/10.0;prefs.edit().putInt("pitch",v).apply();updatePitchTempoLabels();});
        pitchValue=text("0.0 st",10,CYAN,true);fx.addView(pitchValue);
        LinearLayout pitchPresets=new LinearLayout(this);for(double st:new double[]{-12,-7,-5,0,5,7,12})pitchPresets.addView(button((st>0?"+":"")+((int)st),()->setPitchPreset(st)),new LinearLayout.LayoutParams(0,-2,1));fx.addView(pitchPresets);
        pitchModeButton=button("PITCH LOCK · ON",()->togglePitchMode());fx.addView(pitchModeButton);
        qualityButton=button("STRETCH QUALITY · BALANCED",()->chooseStretchQuality());fx.addView(qualityButton);
        tempoBar=addSlider(fx,"Tempo · 0.50× bis 2.00×",0,150,50,v->{tempoPercent=v-50;prefs.edit().putInt("tempo",v).apply();updatePitchTempoLabels();});
        tempoValue=text("1.00× · 0%",10,CYAN,true);fx.addView(tempoValue);
        LinearLayout tempoPresets=new LinearLayout(this);for(double x:new double[]{0.5,0.75,0.9,1.0,1.1,1.25,1.5,2.0})tempoPresets.addView(button(String.format(Locale.US,"%.2gx",x),()->setTempoPreset(x)),new LinearLayout.LayoutParams(0,-2,1));fx.addView(tempoPresets);
        fx.addView(button("BPM SYNC · QUELL-BPM / ZIEL-BPM",()->showTempoBpmDialog()));
        toneBar=addSlider(fx,"Tone · warm / bright",0,240,120,v->{dsp.setTone((v-120)/10.0);prefs.edit().putInt("tone",v).apply();applySystemMix();});
        bassBar=addSlider(fx,"Bass shelf · 0 bis +12 dB",0,120,0,v->{dsp.setBass(v/10.0);prefs.edit().putInt("pcm_bass",v).apply();applySystemMix();});
        TextView hint=text("Pitch/Tempo werden beim Tippen auf RENDER + PLAY neu berechnet. Pitch Lock hält die Tonhöhe bei Tempoänderungen stabil. Varispeed koppelt Geschwindigkeit und Tonhöhe. Nur für WAV im Pocket-Mixer, nicht für Spotify.",10,MUTED,false);hint.setPadding(0,8,0,0);fx.addView(hint);'''
rep(old,new,'replace fx controls')
anchor='    private void chooseWav(){'
helpers='''    private void updatePitchTempoLabels(){
        if(pitchValue!=null)pitchValue.setText(String.format(Locale.US,"%+.1f Halbtöne",pitchSemitones));
        if(tempoValue!=null){double x=1.0+tempoPercent/100.0;tempoValue.setText(String.format(Locale.US,"%.2f× · %+.0f%%",x,tempoPercent));}
    }
    private void setPitchPreset(double semitones){int progress=Math.max(0,Math.min(240,(int)Math.round(120+semitones*10)));pitchBar.setProgress(progress);pitchSemitones=(progress-120)/10.0;prefs.edit().putInt("pitch",progress).apply();updatePitchTempoLabels();}
    private void setTempoPreset(double multiplier){int progress=Math.max(0,Math.min(150,(int)Math.round((multiplier-.5)*100)));tempoBar.setProgress(progress);tempoPercent=progress-50;prefs.edit().putInt("tempo",progress).apply();updatePitchTempoLabels();}
    private void togglePitchMode(){preservePitch=!preservePitch;prefs.edit().putBoolean("pitch_lock",preservePitch).apply();updatePitchModeButton();}
    private void updatePitchModeButton(){if(pitchModeButton!=null)pitchModeButton.setText(preservePitch?"PITCH LOCK · ON":"VARISPEED · ON");}
    private void chooseStretchQuality(){String[] names={"FAST · geringe Rechenlast","BALANCED · Standard","HIGH · längere Analysefenster"};new AlertDialog.Builder(this).setTitle("Time-Stretch-Qualität").setSingleChoiceItems(names,stretchQuality,(d,w)->{stretchQuality=w;prefs.edit().putInt("stretch_quality",w).apply();updateQualityButton();d.dismiss();}).setNegativeButton("ABBRECHEN",null).show();}
    private void updateQualityButton(){if(qualityButton!=null)qualityButton.setText("STRETCH QUALITY · "+new String[]{"FAST","BALANCED","HIGH"}[Math.max(0,Math.min(2,stretchQuality))]);}
    private void showTempoBpmDialog(){LinearLayout box=new LinearLayout(this);box.setOrientation(1);box.setPadding(24,8,24,0);EditText sourceBpm=new EditText(this);sourceBpm.setSingleLine(true);sourceBpm.setInputType(2);sourceBpm.setHint("Quell-BPM z. B. 120");EditText targetBpm=new EditText(this);targetBpm.setSingleLine(true);targetBpm.setInputType(2);targetBpm.setHint("Ziel-BPM z. B. 128");box.addView(sourceBpm);box.addView(targetBpm);new AlertDialog.Builder(this).setTitle("Tempo nach BPM berechnen").setView(box).setPositiveButton("ÜBERNEHMEN",(d,w)->{try{double a=Double.parseDouble(sourceBpm.getText().toString().trim()),b=Double.parseDouble(targetBpm.getText().toString().trim());if(a<30||a>300||b<30||b>300)throw new NumberFormatException();setTempoPreset(b/a);}catch(Exception e){Toast.makeText(this,"Bitte BPM zwischen 30 und 300 eingeben",Toast.LENGTH_SHORT).show();}}).setNegativeButton("ABBRECHEN",null).show();}
'''
rep(anchor,helpers+anchor,'insert pitch tempo helpers')
rep('private void playWav(){if(player!=null)player.play(pitchSemitones,tempoPercent);}',
    'private void playWav(){if(player!=null)player.play(pitchSemitones,tempoPercent,preservePitch,stretchQuality);}', 'play params')
rep('pitchSemitones=(pitchBar.getProgress()-120)/10.0;tempoPercent=tempoBar.getProgress()-50;dsp.setMaster',
    'pitchSemitones=(pitchBar.getProgress()-120)/10.0;tempoPercent=tempoBar.getProgress()-50;preservePitch=prefs.getBoolean("pitch_lock",true);stretchQuality=Math.max(0,Math.min(2,prefs.getInt("stretch_quality",1)));updatePitchTempoLabels();updatePitchModeButton();updateQualityButton();dsp.setMaster','restore values')
rep('.putInt("tempo",tempoBar.getProgress());',
    '.putInt("tempo",tempoBar.getProgress()).putBoolean("pitch_lock",preservePitch).putInt("stretch_quality",stretchQuality);','save options')
rep('new StringBuilder("1|").append(masterBar.getProgress())',
    'new StringBuilder("2|").append(masterBar.getProgress())','profile version')
rep(".append(tempoBar.getProgress()).append('|');", ".append(tempoBar.getProgress()).append('|').append(preservePitch?1:0).append('|').append(stretchQuality).append('|');",'profile options append')
rep('if(parts.length!=7){Toast.makeText(this,"Profil ist beschädigt"',
    'if(parts.length!=7&&parts.length!=9){Toast.makeText(this,"Profil ist beschädigt"','profile compatibility')
rep('String[] bands=parts[6].split(",");', 'String[] bands=parts[parts.length==9?8:6].split(",");', 'profile bands v2')
rep('int[] values=new int[PcmDspEngine.BAND_COUNT];for(int i=0;i<values.length;i++)values[i]=Math.max(0,Math.min(360,Integer.parseInt(bands[i])));',
    'int[] values=new int[PcmDspEngine.BAND_COUNT];for(int i=0;i<values.length;i++)values[i]=Math.max(0,Math.min(360,Integer.parseInt(bands[i])));boolean profilePitchLock=parts.length==9?Integer.parseInt(parts[6])!=0:true;int profileQuality=parts.length==9?Math.max(0,Math.min(2,Integer.parseInt(parts[7]))):1;', 'profile parse options')
rep('pitchSemitones=(pitchBar.getProgress()-120)/10.0;tempoPercent=tempoBar.getProgress()-50;\n            dsp.setMaster',
    'pitchSemitones=(pitchBar.getProgress()-120)/10.0;tempoPercent=tempoBar.getProgress()-50;preservePitch=profilePitchLock;stretchQuality=profileQuality;updatePitchTempoLabels();updatePitchModeButton();updateQualityButton();\n            dsp.setMaster','profile apply options')
rep('.putInt("tempo",tempoBar.getProgress());\n            for(int i=0;i<values.length;i++)e.putInt',
    '.putInt("tempo",tempoBar.getProgress()).putBoolean("pitch_lock",preservePitch).putInt("stretch_quality",stretchQuality);\n            for(int i=0;i<values.length;i++)e.putInt','profile persist options')
main.write_text(s,encoding='utf-8')

player=root/'WavPcmPlayer.java'
p=player.read_text(encoding='utf-8')
def prep(old,new,label):
 global p
 if old not in p: raise SystemExit('Missing player context: '+label)
 p=p.replace(old,new,1)
prep('''public synchronized void play(double pitchSemitones,double tempoPercent){
        if(source==null){listener.onState("Zuerst eine WAV-Datei öffnen");return;}
        stop(); stop=false; final long token=++generation; playing=true;
        final float[] input=source; final int inputChannels=channels;
        final double pitch=Math.pow(2,pitchSemitones/12.0);
        final double tempo=1.0+tempoPercent/100.0;
        listener.onState("DSP PREP · PITCH / TEMPO");
        worker=new Thread(()->{try{float[] rendered=transform(input,inputChannels,pitch,tempo);if(token==generation&&!stop)runAudio(rendered,token);}catch(OutOfMemoryError e){if(token==generation){listener.onState("ZU WENIG SPEICHER · KÜRZEREN CLIP LADEN");playing=false;}}},"KilaEQ-Audio");worker.start();
    }''', '''public synchronized void play(double pitchSemitones,double tempoPercent){play(pitchSemitones,tempoPercent,true,1);}
    public synchronized void play(double pitchSemitones,double tempoPercent,boolean preservePitch,int quality){
        if(source==null){listener.onState("Zuerst eine WAV-Datei öffnen");return;}
        stop(); stop=false; final long token=++generation; playing=true;
        final float[] input=source; final int inputChannels=channels;
        final double pitch=Math.pow(2,pitchSemitones/12.0);
        final double tempo=1.0+tempoPercent/100.0;
        final boolean lock=preservePitch;final int q=Math.max(0,Math.min(2,quality));
        listener.onState("RENDER · PITCH "+String.format(java.util.Locale.US,"%+.1f",pitchSemitones)+" st · TEMPO "+String.format(java.util.Locale.US,"%.2fx",tempo)+" · "+(lock?"PITCH LOCK":"VARISPEED"));
        worker=new Thread(()->{try{float[] rendered=transform(input,inputChannels,pitch,tempo,lock,q);if(token==generation&&!stop)runAudio(rendered,token);}catch(OutOfMemoryError e){if(token==generation){listener.onState("ZU WENIG SPEICHER · KÜRZEREN CLIP LADEN");playing=false;}}},"KilaEQ-Audio");worker.start();
    }''','play overload')
prep('''static float[] transform(float[] in,int ch,double pitch,double tempo){
        if(in==null||ch<1||in.length%ch!=0||in.length==0)return new float[0];pitch=(!Double.isNaN(pitch)&&!Double.isInfinite(pitch))?Math.max(.5,Math.min(2,pitch)):1;tempo=(!Double.isNaN(tempo)&&!Double.isInfinite(tempo))?Math.max(.5,Math.min(2,tempo)):1;int inFrames=in.length/ch;int resFrames=Math.max(1,(int)(inFrames/pitch));float[] res=new float[resFrames*ch];
        for(int f=0;f<resFrames;f++){if(Thread.currentThread().isInterrupted())return new float[0];double x=f*pitch;int a=Math.min(inFrames-1,(int)x),b=Math.min(inFrames-1,a+1);double t=x-a;for(int c=0;c<ch;c++)res[f*ch+c]=(float)(in[a*ch+c]*(1-t)+in[b*ch+c]*t);}
        return wsola(res,ch,pitch/tempo);
    }
    private static float[] wsola(float[] in,int ch,double stretch){''', '''static float[] transform(float[] in,int ch,double pitch,double tempo){return transform(in,ch,pitch,tempo,true,1);}
    static float[] transform(float[] in,int ch,double pitch,double tempo,boolean preservePitch,int quality){
        if(in==null||ch<1||in.length%ch!=0||in.length==0)return new float[0];pitch=(!Double.isNaN(pitch)&&!Double.isInfinite(pitch))?Math.max(.25,Math.min(4,pitch)):1;tempo=(!Double.isNaN(tempo)&&!Double.isInfinite(tempo))?Math.max(.5,Math.min(2,tempo)):1;int inFrames=in.length/ch;double rateFactor=preservePitch?pitch:pitch*tempo;int resFrames=Math.max(1,(int)Math.round(inFrames/rateFactor));float[] res=new float[resFrames*ch];
        for(int f=0;f<resFrames;f++){if(Thread.currentThread().isInterrupted())return new float[0];double x=f*rateFactor;int a=Math.min(inFrames-1,(int)x),b=Math.min(inFrames-1,a+1);double t=x-a;for(int c=0;c<ch;c++)res[f*ch+c]=(float)(in[a*ch+c]*(1-t)+in[b*ch+c]*t);}
        if(!preservePitch)return res;
        return wsola(res,ch,pitch/tempo,Math.max(0,Math.min(2,quality)));
    }
    private static float[] wsola(float[] in,int ch,double stretch,int quality){''','transform and quality')
prep('''int limit=Math.min(n,outFrames)/2,win=64;
        while(win*2<=limit&&win<2048)win*=2;
        int overlap=win/4,hop=win-overlap,search=Math.max(8,win/16);''', '''int limit=Math.min(n,outFrames)/2;
        int minWin=quality==0?64:(quality==1?128:256),maxWin=quality==0?512:(quality==1?1024:2048),win=Math.min(minWin,Math.max(32,limit));
        while(win*2<=limit&&win<maxWin)win*=2;
        int overlap=win/4,hop=win-overlap,search=Math.max(8,win/16);''','quality windows')
player.write_text(p,encoding='utf-8')

build=Path('kila_latest/reconstructed_project/app/build.gradle')
g=build.read_text(encoding='utf-8').replace('versionCode 5','versionCode 6').replace("versionName '2.1.2'","versionName '2.1.3'")
build.write_text(g,encoding='utf-8')

test=Path('kila_latest/verification/src/com/kila/audioeq/AudioDspSmokeTest.java')
t=test.read_text(encoding='utf-8')
old = "  float[] shortClip=new float[2048];for(int i=0;i<shortClip.length;i++)shortClip[i]=(float)Math.sin(2*Math.PI*440*i/48000);\n  float[] shortFast=(float[])m.invoke(null,shortClip,1,1.0,1.5);\n  if(shortFast.length!=1365)throw new AssertionError(\"short clip tempo ignored: \"+shortFast.length);\n  System.out.println(\"PASS DSP bounded output; extreme 31-band stress; NaN guard; invalid-block guard; pitch +12 semitones=\"+hz+\" Hz; tempo +50% frames=\"+faster.length+\"; short clip frames=\"+shortFast.length);"
new = "  float[] shortClip=new float[2048];for(int i=0;i<shortClip.length;i++)shortClip[i]=(float)Math.sin(2*Math.PI*440*i/48000);\n  float[] shortFast=(float[])m.invoke(null,shortClip,1,1.0,1.5);\n  if(shortFast.length!=1365)throw new AssertionError(\"short clip tempo ignored: \"+shortFast.length);\n  Method advanced=WavPcmPlayer.class.getDeclaredMethod(\"transform\",float[].class,int.class,double.class,double.class,boolean.class,int.class);advanced.setAccessible(true);\n  float[] down=(float[])advanced.invoke(null,sine,1,Math.pow(2,-12.0/12.0),1.0,true,1);double downHz=peakHz(down,sr);if(Math.abs(downHz-220)>15)throw new AssertionError(\"pitch -12=\"+downHz);\n  float[] locked=(float[])advanced.invoke(null,sine,1,Math.pow(2,7.0/12.0),1.25,true,2);double lockedHz=peakHz(locked,sr);if(Math.abs(lockedHz-659.25)>15)throw new AssertionError(\"pitch lock +7 at 1.25x=\"+lockedHz);if(Math.abs(locked.length-(int)(n/1.25))>3000)throw new AssertionError(\"pitch lock tempo duration=\"+locked.length);\n  float[] varispeed=(float[])advanced.invoke(null,sine,1,2.0,1.5,false,0);double varispeedHz=peakHz(varispeed,sr);if(Math.abs(varispeedHz-1320)>20||Math.abs(varispeed.length-(int)(n/3.0))>10)throw new AssertionError(\"varispeed failed=\"+varispeedHz);\n  System.out.println(\"PASS DSP pitch up/down, pitch-lock tempo independence, varispeed, quality modes, limiter, WAV parser\");"
if old not in t: raise SystemExit('Smoke test patch context missing')
t=t.replace(old,new,1)
test.write_text(t,encoding='utf-8')
print('Applied Kila EQ 2.1.3 pitch/tempo controls and DSP modes')