"""Runs inside a visible Blender. Polls blender/queue for *.py jobs and executes them in the live session,
so the viewport shows assets appearing as they are generated. Results go to <job>.log"""
import bpy, os, sys, glob, io, time, traceback, contextlib
ROOT = os.path.dirname(os.path.abspath(__file__)); Q = os.path.join(ROOT, 'queue')
if ROOT not in sys.path: sys.path.insert(0, ROOT)
def tick():
    for f in sorted(glob.glob(os.path.join(Q, '*.py'))):
        run = f[:-3] + '.running'; os.replace(f, run); out = io.StringIO(); t = time.time(); ok = True
        try:
            with contextlib.redirect_stdout(out):
                exec(compile(open(run, encoding='utf8').read(), f, 'exec'), {'__name__': '__main__', '__file__': f})
        except Exception: ok = False; out.write(traceback.format_exc())
        os.replace(run, f[:-3] + '.done')
        with open(f[:-3] + '.log', 'w', encoding='utf8') as h: h.write(f"{'OK' if ok else 'FAIL'} {time.time()-t:.1f}s\n" + out.getvalue())
    return 0.4
bpy.context.preferences.view.show_splash = False
bpy.context.preferences.view.render_display_type = 'NONE'
bpy.app.timers.register(tick, first_interval=1.0, persistent=True)
def start():
    if not bpy.data.filepath:  # only clear the factory scene, never an opened file
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type == 'VIEW_3D':
                s = a.spaces.active; s.shading.type = 'MATERIAL'; s.clip_end = 2000
bpy.app.timers.register(start, first_interval=0.5)
