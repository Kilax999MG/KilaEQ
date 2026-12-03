#!/usr/bin/env python3
from pathlib import Path

root = Path('kila_latest/reconstructed_project')
main = root / 'app/src/main/java/com/kila/audioeq/MainActivity.java'
s = main.read_text(encoding='utf-8')

def replace(old, new, label):
    global s
    if old not in s:
        raise SystemExit(f'Patch context missing: {label}')
    s = s.replace(old, new, 1)

replace('import android.media.audiofx.BassBoost;', 'import android.media.audiofx.BassBoost;\nimport android.media.audiofx.LoudnessEnhancer;', 'LoudnessEnhancer import')
replace('private Equalizer systemEq; private BassBoost systemBass; private LinearLayout root,systemBands;', 'private Equalizer systemEq; private BassBoost systemBass; private LoudnessEnhancer systemLoudness; private LinearLayout root,systemBands;', 'effect field')
replace('dsp.setMaster(v/100.0);prefs.edit().putInt("pcm_master",v).apply();', 'dsp.setMaster(v/100.0);prefs.edit().putInt("pcm_master",v).apply();applySystemMix();', 'master mirror')
replace('title("31-BAND PARAMETRIC EQ · PCM");TextView info=text("31 echte DSP-Bänder · −24 bis +12 dB · WAV-Player"', 'title("31-BAND PARAMETRIC EQ · WAV + GLOBAL MIX");TextView info=text("31 echte DSP-Bänder für WAV · auf Geräte-EQ-Bänder für globalen Mix umgerechnet"', 'EQ label')
replace('dsp.setTone((v-120)/10.0);prefs.edit().putInt("tone",v).apply();', 'dsp.setTone((v-120)/10.0);prefs.edit().putInt("tone",v).apply();applySystemMix();', 'tone mirror')
replace('dsp.setBass(v/10.0);prefs.edit().putInt("pcm_bass",v).apply();', 'dsp.setBass(v/10.0);prefs.edit().putInt("pcm_bass",v).apply();applySystemMix();', 'bass mirror')
replace('TextView hint=text("Pitch und Tempo werden unabhängig per WSOLA vorbereitet und gelten beim nächsten Start der WAV-Wiedergabe. Tone, EQ, Bass und Master wirken live."', 'TextView hint=text("Pitch und Tempo: WAV-only. Tone, EQ, Bass und Master-Boost werden zusätzlich in den globalen Android-Mix gespiegelt, sofern das Gerät es zulässt."', 'FX hint')
replace('TextView note=text("System-EQ/BassBoost sind geräteabhängige Android-Effekte. Der interne PCM-DSP verarbeitet ausschließlich die hier geladene WAV-Wiedergabe und greift nicht in fremde Apps wie Spotify ein."', 'TextView note=text("GLOBAL OUTPUT · EQ / Tone / Bass / Master-Boost werden zusätzlich auf Androids globalen Audio-Mix (Session 0) übertragen. Das kann Spotify und andere Apps erfassen, ist auf Android offiziell veraltet und je nach Samsung-/Android-Audiotreiber nicht garantiert. Pitch und Tempo bleiben WAV-only: Android erlaubt Kila EQ keinen Zugriff auf den Spotify-Audiostream."', 'global limitation note')
replace('dsp.setBand(i,db);prefs.edit().putInt("pcm_band_"+i,v).apply();', 'dsp.setBand(i,db);prefs.edit().putInt("pcm_band_"+i,v).apply();applySystemMix();', '31-band mirror')
replace('private void initSystemEffects(){try{systemEq=new Equalizer(0,0);systemEq.setEnabled(true);systemBass=new BassBoost(0,0);systemBass.setEnabled(true);buildSystemBands();status.setText("SYSTEM EQ ACTIVE · "+systemEq.getNumberOfBands()+" HARDWARE BANDS");status.setTextColor(CYAN);}catch(Exception e){status.setText("SYSTEM EQ UNAVAILABLE · PCM PLAYER READY");status.setTextColor(0xFFFFB45C);}}', '''private void initSystemEffects(){
        try{systemEq=new Equalizer(0,0);systemEq.setEnabled(true);}catch(Exception ignored){systemEq=null;}
        try{systemBass=new BassBoost(0,0);systemBass.setEnabled(true);}catch(Exception ignored){systemBass=null;}
        try{systemLoudness=new LoudnessEnhancer(0);systemLoudness.setEnabled(true);}catch(Exception ignored){systemLoudness=null;}
        if(systemEq!=null){buildSystemBands();status.setText("GLOBAL MIX · "+systemEq.getNumberOfBands()+" BANDS · DEVICE DEPENDENT");status.setTextColor(CYAN);}
        else{systemBandCount.setText("Globaler Android-EQ nicht verfügbar");status.setText("GLOBAL AUDIO EFFECTS UNAVAILABLE · PCM READY");status.setTextColor(0xFFFFB45C);}
        applySystemMix();
    }
    /** Mirrors compatible Pocket Mixer controls into Android's legacy global output session (0). */
    private void applySystemMix(){
        if(restoring)return;
        if(systemEq!=null)try{
            double[] gains=dsp.getBands();short[] range=systemEq.getBandLevelRange();short count=systemEq.getNumberOfBands();
            double tone=(toneBar==null?120:toneBar.getProgress()-120)/10.0;
            double bass=(bassBar==null?0:bassBar.getProgress()/10.0);
            for(short i=0;i<count;i++){
                double hz=Math.max(20.0,systemEq.getCenterFreq(i)/1000.0);
                double db=interpolateBand(gains,hz);
                double position=Math.log(hz/20.0)/Math.log(20000.0/20.0);
                db+=tone*.55*(1.0-2.0*Math.max(0,Math.min(1,position)));
                db+=bass/(1.0+Math.pow(hz/140.0,2.0));
                int manualOffset=prefs.getInt("system_band_"+i,0);
                db+=manualOffset/100.0;
                int level=(int)Math.round(db*100.0);
                level=Math.max(range[0],Math.min(range[1],level));
                systemEq.setBandLevel(i,(short)level);
            }
        }catch(Exception e){status.setText("GLOBAL EQ CONTROL LOST · CHECK DEVICE EFFECTS");status.setTextColor(0xFFFFB45C);}
        if(systemBass!=null)try{int strength=systemBassBar==null?prefs.getInt("system_bass",0):systemBassBar.getProgress();systemBass.setStrength((short)Math.max(0,Math.min(1000,strength)));}catch(Exception ignored){}
        if(systemLoudness!=null)try{int master=masterBar==null?100:masterBar.getProgress();systemLoudness.setTargetGain(Math.max(0,master-100)*12);}catch(Exception ignored){}
    }
    private double interpolateBand(double[] gains,double hz){
        if(gains==null||gains.length==0)return 0;
        int[] f=PcmDspEngine.FREQUENCIES;
        if(hz<=f[0])return gains[0];if(hz>=f[f.length-1])return gains[gains.length-1];
        for(int i=0;i<f.length-1;i++)if(hz>=f[i]&&hz<=f[i+1]){
            double t=Math.log(hz/f[i])/Math.log((double)f[i+1]/f[i]);
            return gains[i]+(gains[i+1]-gains[i])*t;
        }
        return 0;
    }''', 'global effects and interpolation')
replace('try{systemEq.setBandLevel(i,(short)prefs.getInt("system_band_"+i,0));}catch(Exception ignored){}int hz=systemEq.getCenterFreq(i)/1000;', 'int hz=systemEq.getCenterFreq(i)/1000;', 'manual offset slider')
replace('if(user&&systemEq!=null)try{systemEq.setBandLevel(band,(short)(v+range[0]));prefs.edit().putInt("system_band_"+band,v+range[0]).apply();}catch(Exception ignored){}', 'if(user&&systemEq!=null)try{prefs.edit().putInt("system_band_"+band,v+range[0]).apply();applySystemMix();}catch(Exception ignored){}', 'manual offset listener')
replace('private void resetSystemEq(){if(systemEq==null)return;for(short i=0;i<systemEq.getNumberOfBands();i++)try{systemEq.setBandLevel(i,(short)0);prefs.edit().putInt("system_band_"+i,0).apply();}catch(Exception ignored){}buildSystemBands();}', 'private void resetSystemEq(){if(systemEq==null)return;for(short i=0;i<systemEq.getNumberOfBands();i++)try{systemEq.setBandLevel(i,(short)0);prefs.edit().putInt("system_band_"+i,0).apply();}catch(Exception ignored){}buildSystemBands();applySystemMix();}', 'reset system eq mirror')
replace('buildSystemBands();}\n    private void openSpotify()', 'buildSystemBands();applySystemMix();}\n    private void openSpotify()', 'system preset mirror')
replace('restoring=false;}', 'restoring=false;applySystemMix();}', 'restore mirror')
replace('restoring=false;save();}', 'restoring=false;save();applySystemMix();}', 'preset mirror')
replace('for(int i=0;i<values.length;i++)e.putInt("pcm_band_"+i,values[i]);e.apply();', 'for(int i=0;i<values.length;i++)e.putInt("pcm_band_"+i,values[i]);e.apply();applySystemMix();', 'profile mirror')
replace('try{if(systemBass!=null){systemBass.setEnabled(false);systemBass.release();}}catch(Exception ignored){}systemEq=null;systemBass=null;', 'try{if(systemBass!=null){systemBass.setEnabled(false);systemBass.release();}}catch(Exception ignored){}try{if(systemLoudness!=null){systemLoudness.setEnabled(false);systemLoudness.release();}}catch(Exception ignored){}systemEq=null;systemBass=null;systemLoudness=null;', 'release loudness')

main.write_text(s, encoding='utf-8')
gradle = root / 'app/build.gradle'
g = gradle.read_text(encoding='utf-8').replace('versionCode 4', 'versionCode 5').replace("versionName '2.1.1'", "versionName '2.1.2'")
gradle.write_text(g, encoding='utf-8')
print('Applied Kila EQ 2.1.2 global-mix patch')
