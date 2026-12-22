"""Tone statistics (luma percentiles, saturation, hue balance) for matching the grade to the reference images."""
import sys, subprocess, numpy as np
for p in sys.argv[1:]:
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'scale=640:360', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-frames:v', '1', '-'], capture_output=True).stdout; a = np.frombuffer(b, np.uint8).reshape(-1, 3) / 255.; l = a @ [.2126, .7152, .0722]; s = (a.max(1) - a.min(1)) / (a.max(1) + 1e-3); m = a.mean(0)
    sh = a[l < np.percentile(l, 35)].mean(0); hi = a[l > np.percentile(l, 85)].mean(0); print(f"{p.split('/')[-1]:8s} p5/25/50/75/95", *(f'{np.percentile(l, q):.2f}' for q in (5, 25, 50, 75, 95)), f' sat {s.mean():.2f}  mean', m.round(2), 'shadow', sh.round(3), 'high', hi.round(2))
