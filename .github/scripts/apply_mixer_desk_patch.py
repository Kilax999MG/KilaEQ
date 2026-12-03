# Trigger corrected mixer desk build after ensuring source write
from pathlib import Path
main=Path("kila_latest/reconstructed_project/app/src/main/java/com/kila/audioeq/MainActivity.java")
s=main.read_text(encoding="utf-8")
def rep(old,new,label):
 global s
 if old not in s: raise SystemExit("Missing context: "+label)
 s=s.replace(old,new,1)
rep('    private boolean restoring=false;','''    private boolean restoring=false;
    private final int[] mixerValues=new int[9];
    private final String[] mixerNames={"SUB","BASS","LOW","LOW MID","MID","HIGH MID","PRES","TREBLE","MASTER"};
    private final int[][] mixerRanges={{0,3},{4,7},{8,11},{12,15},{16,19},{20,23},{24,27},{28,30}};
    private final MixerFader[] mixerFaders=new MixerFader[9];
    private final TextView[] mixerValueViews=new TextView[9];''',"fields")
old='''        title("MASTER · HEADROOM");LinearLayout master=panel();masterBar=addSlider(master,"Output / Preamp",0,150,100,v->{dsp.setMaster(v/100.0);prefs.edit().putInt("pcm_master",v).apply();applySystemMix();});
        title("31-BAND PARAMETRIC EQ · WAV + GLOBAL MIX");TextView info=text("31 echte DSP-Bänder für WAV · auf Geräte-EQ-Bänder für globalen Mix umgerechnet",10,MUTED,false);root.addView(info);LinearLayout eq=panel();for(int i=0;i<PcmDspEngine.BAND_COUNT;i++)addPcmBand(eq,i);
        LinearLayout presets=new LinearLayout(this);presets.addView(button("FLAT",()->applyPcmPreset("flat")),new LinearLayout.LayoutParams(0,-2,1));presets.addView(button("BASS",()->applyPcmPreset("bass")),new LinearLayout.LayoutParams(0,-2,1));presets.addView(button("CLUB",()->applyPcmPreset("club")),new LinearLayout.LayoutParams(0,-2,1));eq.addView(presets);
        LinearLayout profiles=new LinearLayout(this);profiles.addView(button("SAVE PROFILE",()->saveProfileDialog()),new LinearLayout.LayoutParams(0,-2,1));profiles.addView(button("LOAD PROFILE",()->loadProfileDialog()),new LinearLayout.LayoutParams(0,-2,1));eq.addView(profiles);'''
replacement='''        title("MIXER DESK · −127  /  0  /  +127");
        TextView mixerHint=text("Jeder Kanal hat einen echten Mittelpunkt bei 0. Links: absenken. Rechts: anheben. Alle Fader steuern den WAV-DSP und, soweit Android es zulässt, den globalen Geräte-Mix.",10,MUTED,false);mixerHint.setPadding(2,0,2,8);root.addView(mixerHint);
        LinearLayout mixerPanel=panel();HorizontalScrollView mixerScroll=new HorizontalScrollView(this);mixerScroll.setHorizontalScrollBarEnabled(true);LinearLayout mixerRow=new LinearLayout(this);mixerRow.setGravity(Gravity.CENTER_VERTICAL);mixerRow.setPadding(dp(4),dp(8),dp(4),dp(8));
        for(int i=0;i<9;i++){final int channel=i;LinearLayout strip=new LinearLayout(this);strip.setOrientation(1);strip.setGravity(Gravity.CENTER_HORIZONTAL);strip.setPadding(dp(4),dp(4),dp(4),dp(4));strip.setBackground(shape(0xFF121A1D,dp(12)));LinearLayout.LayoutParams slp=new LinearLayout.LayoutParams(dp(76),dp(258));slp.leftMargin=dp(4);slp.rightMargin=dp(4);mixerRow.addView(strip,slp);TextView name=text(mixerNames[i],10,Color.WHITE,true);name.setGravity(Gravity.CENTER);strip.addView(name,new LinearLayout.LayoutParams(-1,dp(22)));TextView range=text("+127",9,MUTED,false);range.setGravity(Gravity.CENTER);strip.addView(range,new LinearLayout.LayoutParams(-1,dp(16)));MixerFader fader=new MixerFader(this,i);mixerFaders[i]=fader;LinearLayout.LayoutParams flp=new LinearLayout.LayoutParams(dp(58),dp(164));strip.addView(fader,flp);TextView low=text("−127",9,MUTED,false);low.setGravity(Gravity.CENTER);strip.addView(low,new LinearLayout.LayoutParams(-1,dp(16)));TextView val=text("0",12,CYAN,true);val.setGravity(Gravity.CENTER);strip.addView(val,new LinearLayout.LayoutParams(-1,dp(22)));mixerValueViews[i]=val;fader.setOnValueChanged(v->{mixerValues[channel]=v;val.setText(v>0?"+"+v:""+v);applyMixerChannel(channel,v);});}
        mixerScroll.addView(mixerRow);mixerPanel.addView(mixerScroll);LinearLayout mixerActions=new LinearLayout(this);mixerActions.addView(button("ALL ZERO",()->resetMixer()),new LinearLayout.LayoutParams(0,-2,1));mixerActions.addView(button("SAVE SCENE",()->saveProfileDialog()),new LinearLayout.LayoutParams(0,-2,1));mixerActions.addView(button("LOAD SCENE",()->loadProfileDialog()),new LinearLayout.LayoutParams(0,-2,1));mixerPanel.addView(mixerActions);
        masterBar=new SeekBar(this);masterBar.setMax(150);masterBar.setProgress(100);masterBar.setVisibility(View.GONE);root.addView(masterBar);
        root.addView(button("31-BAND DETAIL · PRESETS · PROFILE",()->showAdvancedEqDialog()));
        LinearLayout hiddenBandCache=new LinearLayout(this);hiddenBandCache.setOrientation(1);hiddenBandCache.setVisibility(View.GONE);for(int i=0;i<PcmDspEngine.BAND_COUNT;i++)addPcmBand(hiddenBandCache,i);root.addView(hiddenBandCache);'''
rep(old,replacement,"mixer layout")

main.write_text(s,encoding="utf-8")
print("Saved mixer desk layout and fields")
