"""Post-production editor: join Blender shots, burn subtitles, mix voice/music/SFX and export MP4.

Usage: python blender_scripts/edit_video.py --spec production/edit.template.json
Requires ffmpeg and ffprobe on PATH. Audio tracks are user-supplied/licensed files.
"""
import argparse, json, os, subprocess, sys

def probe_duration(path):
    out=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",path],text=True)
    return float(out.strip())

def run(spec):
    clips=spec.get("clips") or ([{"path":spec["video"]}] if spec.get("video") else [])
    if not clips: raise ValueError("Provide video or a non-empty clips list.")
    output=os.path.abspath(spec.get("output","renders/final_edited.mp4"))
    os.makedirs(os.path.dirname(output),exist_ok=True)
    cmd=["ffmpeg","-y"]
    durations=[]
    for clip in clips:
        path=os.path.abspath(clip["path"])
        if not os.path.isfile(path): raise FileNotFoundError("Video clip not found: "+path)
        cmd+=["-i",path]
        durations.append(float(clip.get("duration") or (probe_duration(path)-float(clip.get("start",0)))))
    audio=[]
    for kind in ("voiceover","music"):
        track=spec.get(kind)
        if track:
            path=os.path.abspath(track["path"] if isinstance(track,dict) else track)
            if not os.path.isfile(path): raise FileNotFoundError(kind+" file not found: "+path)
            cmd+=["-i",path]; audio.append((kind,len(clips)+len(audio),track if isinstance(track,dict) else {}))
    for sfx in spec.get("sfx",[]):
        path=os.path.abspath(sfx["path"])
        if not os.path.isfile(path): raise FileNotFoundError("SFX file not found: "+path)
        cmd+=["-i",path]; audio.append(("sfx",len(clips)+len(audio),sfx))
    filters=[]; video_labels=[]
    width,height=spec.get("resolution",[1920,1080]); fps=int(spec.get("fps",30))
    for i,clip in enumerate(clips):
        start=float(clip.get("start",0)); duration=durations[i]
        label=f"v{i}"
        filters.append(f"[{i}:v]trim=start={start}:duration={duration},setpts=PTS-STARTPTS,scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,fps={fps},setsar=1,format=yuv420p[{label}]")
        video_labels.append(f"[{label}]")
    if len(video_labels)==1: filters.append(f"{video_labels[0]}null[vjoined]")
    else: filters.append("".join(video_labels)+f"concat=n={len(video_labels)}:v=1:a=0[vjoined]")
    total=sum(durations)
    vchain="[vjoined]"
    subs=spec.get("subtitles")
    if subs:
        path=os.path.abspath(subs)
        if not os.path.isfile(path): raise FileNotFoundError("Subtitle file not found: "+path)
        escaped=path.replace("\\","/").replace(":","\\:")
        filters.append(f"{vchain}subtitles='{escaped}'[vsub]"); vchain="[vsub]"
    fade=float(spec.get("fade_seconds",0))
    if fade>0 and total>fade*2:
        filters.append(f"{vchain}fade=t=in:st=0:d={fade},fade=t=out:st={total-fade}:d={fade}[vout]")
    else: filters.append(f"{vchain}null[vout]")
    audio_labels=[]
    voice_label=None
    for kind,index,track in audio:
        delay=int(float(track.get("start",0))*1000)
        volume=float(track.get("volume",1.0))
        label=f"a{index}"
        chain=f"[{index}:a]aresample=48000,volume={volume}"
        if delay: chain+=f",adelay={delay}|{delay}"
        chain+=f"[{label}]"; filters.append(chain)
        if kind=="voiceover": voice_label=label
        audio_labels.append((kind,label))
    music=next((label for kind,label in audio_labels if kind=="music"),None)
    if voice_label and music:
        # FFmpeg filter pads are single-consumer: split voiceover so it can both
        # drive the music sidechain and remain audible in the final mix.
        filters.append(f"[{voice_label}]asplit=2[voice_duck][voice_mix]")
        filters.append(f"[{music}][voice_duck]sidechaincompress=threshold=0.035:ratio=8:attack=20:release=350[duckedmusic]")
        mix=["[voice_mix]","[duckedmusic]"]+[f"[{label}]" for kind,label in audio_labels if kind=="sfx"]
    else:
        mix=[f"[{label}]" for kind,label in audio_labels]
    if mix:
        filters.append("".join(mix)+f"amix=inputs={len(mix)}:duration=longest:dropout_transition=2,loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
    cmd+=["-filter_complex",";".join(filters),"-map","[vout]","-shortest"]
    if mix: cmd+=["-map","[aout]","-c:a","aac","-b:a","192k"]
    else: cmd+=["-an"]
    cmd+=["-c:v","libx264","-preset",spec.get("preset","medium"),"-crf",str(spec.get("crf",18)),"-pix_fmt","yuv420p","-movflags","+faststart",output]
    print("POSTPRODUCTION",json.dumps({"clips":len(clips),"duration_seconds":total,"audio_tracks":len(audio),"subtitles":bool(subs),"output":output}))
    subprocess.run(cmd,check=True)
    if not os.path.isfile(output) or os.path.getsize(output)==0: raise RuntimeError("FFmpeg did not create the final MP4.")
    print("EDIT_COMPLETE",output,os.path.getsize(output))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--spec",required=True)
    args=parser.parse_args()
    with open(args.spec,encoding="utf-8") as handle: spec=json.load(handle)
    run(spec)

if __name__=="__main__": main()
