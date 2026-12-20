"""Small mesh primitives for the teaching model. Runs inside Blender only."""
import math
from functools import lru_cache

import bpy
import bmesh
from mathutils import Vector, Matrix

TAU = 2*math.pi
Z = Vector((0, 0, 1))


@lru_cache(maxsize=3)
def sphere(level):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=level, radius=1)
    bm.verts.index_update()
    points = [v.co.copy() for v in bm.verts]
    faces = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return points, faces


class Group:
    """One local mesh per editable assembly instead of thousands of objects."""
    def __init__(self, collection, label, origin=(0, 0, 0), yaw=0):
        self.coll, self.name, self.origin, self.yaw = collection, label, origin, yaw
        self.vertices, self.faces, self.surfaces, self.palette = [], [], [], {}

    def add(self, mat, vertices, faces):
        base = len(self.vertices)
        self.vertices.extend(vertices)
        index = self.palette.setdefault(mat, len(self.palette))
        for face in faces:
            self.faces.append(tuple(base+i for i in face))
            self.surfaces.append(index)

    def box(self, m, x, y, z, w, d, h, angle=0):
        points = [(i*w/2, j*d/2, k*h/2) for k in (-1, 1)
                  for i,j in ((-1,-1), (1,-1), (1,1), (-1,1))]
        if angle:
            rot = Matrix.Rotation(angle, 3, 'Z')
            points = [rot @ Vector(p) for p in points]
        self.add(m, ((u+x, v+y, q+z) for u,v,q in points), [
            (3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)])

    def pipe(self, m, start, end, radius, tip=None, sides=10):
        start, end = Vector(start), Vector(end)
        if tip is None:
            tip = radius
        direction = (end-start).normalized()
        u = direction.orthogonal().normalized()
        v = direction.cross(u)
        ring = [u*math.cos(i*TAU/sides) + v*math.sin(i*TAU/sides) for i in range(sides)]
        points = [p+r*offset for p,r in ((start,radius), (end,tip)) for offset in ring]
        faces = [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
        faces.extend([range(sides-1,-1,-1), range(sides,sides*2)])
        self.add(m, points, faces)

    def ball(self, mat, center, radii, detail=2):
        v, f = sphere(detail)
        self.add(mat, [Vector(center)+p*Vector(radii) for p in v], f)

    def loop(self, mat, path, radius=.05, sides=8):
        """Closed pipe in a vertical or horizontal plane, no overlapping caps."""
        path = [Vector(p) for p in path]
        normal = (path[1]-path[0]).cross(path[2]-path[1]).normalized()
        vs, fs, count = [], [], len(path)
        for i, p in enumerate(path):
            tangent = (path[(i+1)%count]-path[i-1]).normalized()
            cross = tangent.cross(normal)
            for j in range(sides):
                angle = j*TAU/sides
                vs.append(p+radius*(math.cos(angle)*normal + math.sin(angle)*cross))
                a, b = i*sides, ((i+1)%count)*sides
                k = (j+1)%sides
                fs.append((a+j,a+k,b+k,b+j))
        self.add(mat, vs, fs)

    def finish(self, bevel=0):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.vertices, [], self.faces)
        for material in self.palette:
            mesh.materials.append(material)
        mesh.polygons.foreach_set("material_index", self.surfaces)
        mesh.update()
        ob = bpy.data.objects.new(self.name, mesh)
        self.coll.objects.link(ob)
        ob.location = self.origin
        ob.rotation_euler.z = math.radians(self.yaw)
        if bevel:
            mod = ob.modifiers.new("倒角", 'BEVEL')
            mod.width, mod.segments = bevel, 2
            mod.limit_method = 'ANGLE'
            mod.harden_normals = True
        return ob
