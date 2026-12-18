"""Start the MCP for Blender addon's socket server inside a GUI Blender.

Run: Blender --python tools/blender/start-mcp.py -- --port 9876
Used by the props pipeline (art/props/README.md): one Blender per Pi worker,
each on its own port. Asset download services in the addon stay off.
"""
import sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PORT = int(argv[argv.index("--port") + 1]) if "--port" in argv else 9876

if "addon" not in bpy.context.preferences.addons:
    bpy.ops.preferences.addon_enable(module="addon")


def start():
    scene = bpy.context.scene
    scene.blendermcp_port = PORT
    for flag in ("blendermcp_use_polyhaven", "blendermcp_use_hyper3d", "blendermcp_use_hunyuan3d"):
        if hasattr(scene, flag):
            setattr(scene, flag, False)
    server = getattr(bpy.types, "blendermcp_server", None)
    if server is not None and server.running and server.port != PORT:
        bpy.ops.blendermcp.stop_server()
    bpy.ops.blendermcp.start_server()
    print(f"MCP for Blender listening on {PORT}")
    return None


bpy.app.timers.register(start, first_interval=2.0)
