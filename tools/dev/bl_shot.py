import bpy, os, lwlib
with bpy.context.temp_override(window=bpy.context.window_manager.windows[0]): lwlib.redraw(); bpy.ops.screen.screenshot(filepath=os.path.join(lwlib.ROOT,'.cache','bl.png'))
