"""Post-production editor: join Blender shots, burn subtitles, mix voice/music/SFX and export MP4.

Usage: python blender_scripts/edit_video.py --spec production/edit.template.json
Requires ffmpeg and ffprobe on PATH. Audio tracks are user-supplied/licensed files.
"""
import argparse, json, math, os, subprocess, sys


def validate_edit_spec(spec):
    """Reject malformed or unsafe-to-compose edit settings before invoking FFmpeg."""
    errors = []
    if not isinstance(spec, dict):
        return ["Edit spec must be a JSON object."]
    clips = spec.get("clips")
    if clips is None:
        clips = [{"path": spec["video"]}] if isinstance(spec.get("video"), str) else []
    if not isinstance(clips, list) or not clips:
        errors.append("Provide a video path or a non-empty clips list.")
        clips = []
    for i, clip in enumerate(clips):
        if not isinstance(clip, dict) or not isinstance(clip.get("path"), str) or not clip["path"].strip():
            errors.append(f"clips[{i}] must contain a non-empty path.")
            continue
        for field in ("start", "duration"):
            if field in clip:
                value = clip[field]
                if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                    errors.append(f"clips[{i}].{field} must be a finite non-negative number.")
        if "duration" in clip and clip["duration"] == 0:
            errors.append(f"clips[{i}].duration must be greater than zero.")
    resolution = spec.get("resolution", [1920, 1080])
    if (not isinstance(resolution, list) or len(resolution) != 2
            or any(type(x) is not int or not 16 <= x <= 8192 for x in resolution)):
        errors.append("resolution must contain width and height from 16 to 8192.")
    fps = spec.get("fps", 30)
    if type(fps) is not int or not 1 <= fps <= 120:
        errors.append("fps must be an integer from 1 to 120.")
    fade = spec.get("fade_seconds", 0)
    if type(fade) not in (int, float) or not math.isfinite(fade) or fade < 0:
        errors.append("fade_seconds must be a finite non-negative number.")
    preset = spec.get("preset", "medium")
    if not isinstance(preset, str) or preset not in {"ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"}:
        errors.append("preset is not a supported x264 preset.")
    crf = spec.get("crf", 18)
    if type(crf) is not int or not 0 <= crf <= 51:
        errors.append("crf must be an integer from 0 to 51.")
    for kind in ("voiceover", "music"):
        track = spec.get(kind)
        if track is not None:
            if isinstance(track, str):
                track = {"path": track}
            if not isinstance(track, dict) or not isinstance(track.get("path"), str) or not track["path"].strip():
                errors.append(f"{kind} must be a path or an object with a non-empty path.")
                continue
            volume = track.get("volume", 1.0)
            start = track.get("start", 0)
            if type(volume) not in (int, float) or not math.isfinite(volume) or not 0 <= volume <= 10:
                errors.append(f"{kind}.volume must be a finite number from 0 to 10.")
            if type(start) not in (int, float) or not math.isfinite(start) or start < 0:
                errors.append(f"{kind}.start must be a finite non-negative number.")
    sfx = spec.get("sfx", [])
    if not isinstance(sfx, list):
        errors.append("sfx must be a list.")
    else:
        for i, track in enumerate(sfx):
            if not isinstance(track, dict) or not isinstance(track.get("path"), str) or not track["path"].strip():
                errors.append(f"sfx[{i}] must contain a non-empty path.")
                continue
            volume = track.get("volume", 1.0)
            start = track.get("start", 0)
            if type(volume) not in (int, float) or not math.isfinite(volume) or not 0 <= volume <= 10:
                errors.append(f"sfx[{i}].volume must be a finite number from 0 to 10.")
            if type(start) not in (int, float) or not math.isfinite(start) or start < 0:
                errors.append(f"sfx[{i}].start must be a finite non-negative number.")
    if "subtitles" in spec and (not isinstance(spec["subtitles"], str) or not spec["subtitles"].strip()):
        errors.append("subtitles must be a non-empty path.")
    if "output" in spec and (not isinstance(spec["output"], str) or not spec["output"].strip()):
        errors.append("output must be a non-empty path.")
    return errors


def probe_duration(path):
    out=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",path],text=True)
    return float(out.strip())


def resolve_clip_duration(clip, path, source_duration=None):
    """Return a validated clip duration without allowing trims past the source."""
    start = float(clip.get("start", 0))
    source_duration = probe_duration(path) if source_duration is None else source_duration
    if not math.isfinite(source_duration) or source_duration <= 0:
        raise ValueError(f"Invalid source video duration: {path}")
    if start >= source_duration:
        raise ValueError(f"Clip start is beyond the source duration: {path}")
    remaining = source_duration - start
    requested = clip.get("duration")
    duration = remaining if requested is None else float(requested)
    if not math.isfinite(duration) or duration <= 0 or duration > remaining:
        raise ValueError(f"Clip duration is outside the available source range: {path}")
    return duration


def build_audio_output_filter(mix_inputs, total_duration):
    """Mix audio tracks and pad/trim the result to the full video duration."""
    if not mix_inputs:
        return None
    labels = "".join(f"[{label}]" for label in mix_inputs)
    return (
        f"{labels}amix=inputs={len(mix_inputs)}:duration=longest:dropout_transition=2,"
        f"loudnorm=I=-16:TP=-1.5:LRA=11,apad,atrim=duration={total_duration}[aout]"
    )


def run(spec):
    errors = validate_edit_spec(spec)
    if errors:
        raise ValueError("Invalid edit spec: " + "; ".join(errors))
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
        durations.append(resolve_clip_duration(clip, path))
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
        escaped=(path.replace("\\","\\\\").replace("'", "\\'")
                 .replace(":","\\:").replace(",","\\,")
                 .replace("[","\\[").replace("]","\\]").replace(";","\\;"))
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
    audio_filter = build_audio_output_filter(
        [label for label in (item.strip("[]") for item in mix)],
        total,
    )
    if audio_filter:
        filters.append(audio_filter)
    cmd+=["-filter_complex",";".join(filters),"-map","[vout]"]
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
