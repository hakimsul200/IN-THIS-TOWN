import sys, runpy
a = sys.argv[1:]
if '--version' in a or '-v' in a:
    import bpy; print("Blender " + bpy.app.version_string); sys.exit(0)
script = None; exprs = []; rest = []
i = 0
while i < len(a):
    x = a[i]
    if x == '--': rest = a[i+1:]; break
    if x in ('-P', '--python'): script = a[i+1]; i += 2; continue
    if x == '--python-expr': exprs.append(a[i+1]); i += 2; continue
    if x in ('-t', '--threads', '-E', '--engine', '-o', '-s', '-e', '-a'): i += 2; continue
    i += 1
import bpy
sys.argv = ['blender', '--'] + rest
for e in exprs: exec(e, {'__name__': '__main__'})
if script: runpy.run_path(script, run_name='__main__')
