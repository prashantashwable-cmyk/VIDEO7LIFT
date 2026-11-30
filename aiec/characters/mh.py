# -*- coding: utf-8 -*-
"""MakeHuman (hm08) characters in Blender, built straight from the CC0 data files.

No add-on code is installed or executed: this module reads the MakeHuman base mesh,
morph targets, rig/weight JSON and the system asset pack (clothes, hair, skins, eyes)
and builds the character with bpy.  Assets are fetched by aiec/tools/fetch_mh_assets.sh.

    from mh import build_human
    arm = build_human(spec)          # spec: see aiec/characters/specs.py

What you get per character
  * body mesh shaped by the macro system (gender, age, muscle, weight, height,
    proportions, ethnic mix) + optional detail targets (face shape, nose, ...)
  * skin (light/dark texture blend = Indian skin tones), eyes, eyebrows, eyelashes,
    teeth, tongue, hair, clothes, shoes - all fitted with the .mhclo offsets
  * game-engine rig (53 bones) with MakeHuman weights on body and clothes
  * facial shape keys from MakeHuman expression units (mouth open/round/wide,
    blinks, brows) on body and face proxies -> used by lipsync.py
"""
import gzip, json, os
import numpy as np
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
MH = os.environ.get("AIEC_MH", os.path.join(ROOT, "build", "mh"))
DATA = os.path.join(MH, "mpfb", "data")
ASSETS = os.path.join(MH, "assets")

FACE_UNITS = ["mouth-open", "mouth-pursing", "mouth-protusion", "mouth-retraction", "mouth-corner-puller",
              "mouth-compression", "mouth-depression", "mouth-elevation", "mouth-upward-retraction",
              "eye-left-closure", "eye-right-closure", "eye-left-slit", "eye-right-slit",
              "eyebrows-left-inner-up", "eyebrows-right-inner-up", "eyebrows-left-down", "eyebrows-right-down",
              "eyebrows-left-up", "eyebrows-right-up", "nose-left-elevation", "nose-right-elevation"]


def to_bl(a):
    """MakeHuman (decimetres, Y up, facing +Z) -> Blender (metres, Z up, facing -Y)."""
    a = np.asarray(a, dtype=np.float64)
    return np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1) * 0.1


# ---------------------------------------------------------------- file readers
def read_obj(path):
    v, vt, faces, fuv, fg, gid, group = [], [], [], [], [], {}, "default"
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("v "):
                v.append(line.split()[1:4])
            elif line.startswith("vt "):
                vt.append(line.split()[1:3])
            elif line.startswith("f "):
                fi, ti = [], []
                for p in line.split()[1:]:
                    s = p.split("/")
                    fi.append(int(s[0]) - 1)
                    ti.append(int(s[1]) - 1 if len(s) > 1 and s[1] else -1)
                faces.append(fi)
                fuv.append(ti)
                fg.append(gid.setdefault(group, len(gid)))
            elif line.startswith(("g ", "o ")):
                group = line.split(None, 1)[1].strip()
    return {"v": np.array(v, float), "vt": np.array(vt, float) if vt else None,
            "f": faces, "fuv": fuv, "fg": np.array(fg), "groups": gid}


_TCACHE = {}


def target(rel, n=None):
    """Sparse target -> (indices, deltas) in MakeHuman units."""
    p = os.path.join(DATA, "targets", rel)
    if p not in _TCACHE:
        idx, d = [], []
        with gzip.open(p, "rt") as fh:
            for line in fh:
                s = line.split()
                if len(s) >= 4 and not s[0].startswith("#"):
                    idx.append(int(s[0]))
                    d.append([float(x) for x in s[1:4]])
        _TCACHE[p] = (np.array(idx, int), np.array(d, float).reshape(-1, 3))
    return _TCACHE[p]


def target_exists(rel):
    return os.path.exists(os.path.join(DATA, "targets", rel))


def read_kv(path):
    """.mhclo/.mhmat style 'key value...' file -> dict(key -> list of values) + raw lines."""
    out, lines = {}, []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            s = line.split()
            if not s or s[0].startswith("#"):
                continue
            lines.append(s)
            out.setdefault(s[0], []).append(s[1:])
    return out, lines


def read_mhclo(path):
    kv, lines = read_kv(path)
    refs, deletes, mode = [], [], None
    for s in lines:
        if s[0] == "verts":
            mode = "v"
            continue
        if s[0] == "delete_verts":
            mode = "d"
            continue
        if mode == "v":
            try:
                nums = [float(x) for x in s]
            except ValueError:
                if refs:  # a key line after the refs ends the block; before them it is a header
                    mode = None
            else:
                if len(nums) == 9:
                    refs.append(nums)
                elif len(nums) == 1:
                    refs.append([nums[0], nums[0], nums[0], 1, 0, 0, 0, 0, 0])
                continue
        if mode == "d":
            try:
                toks = s
                i = 0
                while i < len(toks):
                    if i + 2 < len(toks) and toks[i + 1] == "-":
                        deletes.extend(range(int(toks[i]), int(toks[i + 2]) + 1))
                        i += 3
                    else:
                        deletes.append(int(toks[i]))
                        i += 1
                continue
            except ValueError:
                mode = None
    r = np.array(refs, float)
    d = os.path.dirname(path)
    scale = {ax: (int(kv[ax + "_scale"][0][0]), int(kv[ax + "_scale"][0][1]), float(kv[ax + "_scale"][0][2]))
             for ax in "xyz" if ax + "_scale" in kv}
    return {"name": kv.get("name", [[os.path.basename(path)]])[0][0],
            "obj": os.path.join(d, kv["obj_file"][0][0]),
            "material": os.path.join(d, kv["material"][0][0]) if "material" in kv else None,
            "idx": r[:, :3].astype(int), "w": r[:, 3:6], "off": r[:, 6:9],
            "scale": scale, "delete": np.array(sorted(set(deletes)), int),
            "z_depth": int(kv.get("z_depth", [[50]])[0][0])}


def fit(clo, coords):
    """Proxy vertex positions from body coords (MakeHuman units)."""
    s = np.ones(3)
    for k, ax in enumerate("xyz"):
        if ax in clo["scale"]:
            a, b, den = clo["scale"][ax]
            s[k] = abs(coords[a, k] - coords[b, k]) / den
    return np.einsum("nk,nkd->nd", clo["w"], coords[clo["idx"]]) + clo["off"] * s


def find_asset(kind, name, ext):
    d = os.path.join(ASSETS, kind, name)
    for f in os.listdir(d):
        if f.endswith(ext):
            return os.path.join(d, f)
    raise FileNotFoundError(f"{kind}/{name}/*{ext}")


# ---------------------------------------------------------------- macro system
_MACRO = None


def macro_def():
    global _MACRO
    if _MACRO is None:
        _MACRO = json.load(open(os.path.join(DATA, "targets", "macrodetails", "macro.json")))["macrotargets"]
    return _MACRO


def part_weights(var, value):
    out = {}
    for p in macro_def()[var]["parts"]:
        lo, hi = max(0.0, p["lowest"]), min(1.0, p["highest"])
        if p["lowest"] <= value <= p["highest"]:
            t = min(1.0, max(0.0, (value - lo) / (hi - lo)))
            if p["low"]:
                out[p["low"]] = out.get(p["low"], 0) + 1 - t
            if p["high"]:
                out[p["high"]] = out.get(p["high"], 0) + t
            break
    return out


def age_value(years):
    """MakeHuman age slider: 0 = 1 yr, 0.1875 = 11 yrs, 0.5 = 25 yrs, 1 = 90 yrs."""
    if years < 11:
        return max(0.0, (years - 1) / 10 * 0.1875)
    if years < 25:
        return 0.1875 + (years - 11) / 14 * 0.3125
    return min(1.0, 0.5 + (years - 25) / 65 * 0.5)


def macro_targets(m):
    g, a = part_weights("gender", m["gender"]), part_weights("age", m["age"])
    mu, we = part_weights("muscle", m["muscle"]), part_weights("weight", m["weight"])
    h, pr = part_weights("height", m["height"]), part_weights("proportions", m["proportions"])
    race = m["race"]
    tot = sum(race.values())
    race = {k: v / tot for k, v in race.items()}
    out = {}

    def add(rel, w):
        if w > 1e-6 and target_exists(rel):
            out[rel] = out.get(rel, 0) + w
    for gk, gv in g.items():
        for ak, av in a.items():
            for rk, rv in race.items():
                add(f"macrodetails/{rk}-{gk}-{ak}.target.gz", rv * gv * av)
            for mk, mv in mu.items():
                for wk, wv in we.items():
                    base = gv * av * mv * wv
                    add(f"macrodetails/universal-{gk}-{ak}-{mk}-{wk}.target.gz", base)
                    for hk, hv in h.items():
                        add(f"macrodetails/height/{gk}-{ak}-{mk}-{wk}-{hk}.target.gz", base * hv)
                    for pk, pv in pr.items():
                        add(f"macrodetails/proportions/{gk}-{ak}-{mk}-{wk}-{pk}.target.gz", base * pv)
    return out


class Base:
    _inst = None

    @classmethod
    def get(cls):
        if cls._inst is None:
            cls._inst = cls()
        return cls._inst

    def __init__(self):
        o = read_obj(os.path.join(DATA, "3dobjs", "base.obj"))
        self.v, self.vt = o["v"], o["vt"]
        self.groups = o["groups"]
        names = {i: g for g, i in o["groups"].items()}
        self.group_verts = {}
        body_faces, body_fuv = [], []
        for f, t, gi in zip(o["f"], o["fuv"], o["fg"]):
            name = names[gi]
            self.group_verts.setdefault(name, set()).update(f)
            if name == "body":
                body_faces.append(f)
                body_fuv.append(t)
        self.body_faces, self.body_fuv = body_faces, body_fuv
        self.body_idx = np.array(sorted(self.group_verts["body"]), int)


def shaped_coords(spec):
    """Base mesh coords (all 19158 verts incl. helpers/joints) for a character spec."""
    base = Base.get()
    m = dict(gender=spec["gender"], age=age_value(spec["age_years"]), muscle=spec.get("muscle", 0.5),
             weight=spec.get("weight", 0.5), proportions=spec.get("proportions", 0.6),
             race=spec["race"], height=spec.get("height_slider", 0.5))
    details = dict(spec.get("details", {}))

    def build(height):
        m["height"] = height
        c = base.v.copy()
        for rel, w in list(macro_targets(m).items()) + list(details.items()):
            if w and target_exists(rel):
                i, d = target(rel)
                c[i] += w * d
        return c

    want = spec.get("height_m")
    c = build(m["height"])
    if want:  # binary-search the height slider, then scale the remainder
        body = base.body_idx
        lo, hi = 0.0, 1.0
        for _ in range(14):
            mid = (lo + hi) / 2
            c = build(mid)
            hgt = (c[body, 1].max() - c[body, 1].min()) / 10
            lo, hi = (mid, hi) if hgt < want else (lo, mid)
        hgt = (c[body, 1].max() - c[body, 1].min()) / 10
        c *= want / hgt
    return c


def unit_deltas(spec, n):
    race = spec["race"]
    tot = sum(race.values())
    out = {}
    for u in FACE_UNITS:
        d = np.zeros((n, 3))
        for r, rv in race.items():
            rel = f"expression/units/{r}/{u}.target.gz"
            if target_exists(rel):
                i, dd = target(rel)
                d[i] += rv / tot * dd
        out[u] = d
    return out


# ---------------------------------------------------------------- materials
def _img(path, colorspace="sRGB"):
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = colorspace
    return im


def _tex(nt, path, colorspace="sRGB", loc=(-600, 0)):
    n = nt.nodes.new("ShaderNodeTexImage")
    n.image = _img(path, colorspace)
    n.location = loc
    return n


def mhmat(path):
    kv, _ = read_kv(path)
    d = os.path.dirname(path)

    def tex(key):
        if key not in kv:
            return None
        p = os.path.join(d, kv[key][0][0])
        return p if os.path.exists(p) else (os.path.join(d, os.path.basename(p))
                                            if os.path.exists(os.path.join(d, os.path.basename(p))) else None)
    return {"diffuse": tex("diffuseTexture"), "normal": tex("normalmapTexture"),
            "transparent": kv.get("transparent", [["False"]])[0][0] == "True",
            "backface": kv.get("backfaceCull", [["True"]])[0][0] == "True",
            "color": [float(x) for x in kv.get("diffuseColor", [[1, 1, 1]])[0]]}


def material_from_mhmat(name, path, roughness=0.6, tint=None, tint_mix=1.0, sheen=0.0, spec=0.5,
                        normal_strength=0.6, value=1.0, alpha_clip=None):
    """Principled material from a .mhmat. tint: recolour while keeping texture detail."""
    mm = mhmat(path)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = spec
    if sheen:
        bsdf.inputs["Sheen Weight"].default_value = sheen
    if mm["diffuse"]:
        t = _tex(nt, mm["diffuse"])
        col = t.outputs["Color"]
        if tint is not None:
            bw = nt.nodes.new("ShaderNodeRGBToBW")
            nt.links.new(col, bw.inputs[0])
            mul = nt.nodes.new("ShaderNodeMix")
            mul.data_type = "RGBA"
            mul.blend_type = "MULTIPLY"
            mul.inputs["Factor"].default_value = 1.0
            # brighten the luminance so a mid-grey texture maps to the tint colour
            gain = nt.nodes.new("ShaderNodeMath")
            gain.operation = "MULTIPLY"
            gain.inputs[1].default_value = 2.0
            nt.links.new(bw.outputs[0], gain.inputs[0])
            nt.links.new(gain.outputs[0], mul.inputs["A"])
            mul.inputs["B"].default_value = (*tint, 1)
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["Factor"].default_value = tint_mix
            nt.links.new(col, mix.inputs["A"])
            nt.links.new(mul.outputs["Result"], mix.inputs["B"])
            col = mix.outputs["Result"]
        if value != 1.0:
            hsv = nt.nodes.new("ShaderNodeHueSaturation")
            hsv.inputs["Value"].default_value = value
            nt.links.new(col, hsv.inputs["Color"])
            col = hsv.outputs["Color"]
        nt.links.new(col, bsdf.inputs["Base Color"])
        if mm["transparent"]:
            alpha = t.outputs["Alpha"]
            if alpha_clip is not None:  # hard cut-out (eye cornea): no see-through film
                gt = nt.nodes.new("ShaderNodeMath")
                gt.operation = "GREATER_THAN"
                gt.inputs[1].default_value = alpha_clip
                nt.links.new(alpha, gt.inputs[0])
                alpha = gt.outputs[0]
            nt.links.new(alpha, bsdf.inputs["Alpha"])
            m.surface_render_method = "DITHERED"
    else:
        bsdf.inputs["Base Color"].default_value = (*mm["color"], 1)
    if mm["normal"]:
        nm = _tex(nt, mm["normal"], "Non-Color", (-600, -350))
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(nm.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    m.use_backface_culling = False
    return m


def skin_material(name, spec):
    """Indian skin: blend MakeHuman light/dark textures (tone 0..1), subsurface, warm tint."""
    age = "old" if spec["age_years"] >= 58 else "middleage" if spec["age_years"] >= 36 else "young"
    sex = "male" if spec["gender"] >= 0.5 else "female"
    light = find_asset("skins", f"{age}_caucasian_{sex}", ".png")
    dark = find_asset("skins", f"{age}_african_{sex}", ".png")
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    t1 = _tex(nt, light, loc=(-800, 200))
    t2 = _tex(nt, dark, loc=(-800, -100))
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = spec.get("skin_tone", 0.5)
    nt.links.new(t1.outputs["Color"], mix.inputs["A"])
    nt.links.new(t2.outputs["Color"], mix.inputs["B"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Hue"].default_value = 0.5
    hsv.inputs["Saturation"].default_value = spec.get("skin_sat", 0.92)
    hsv.inputs["Value"].default_value = spec.get("skin_value", 1.0)
    nt.links.new(mix.outputs["Result"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Subsurface Weight"].default_value = 0.12
    bsdf.inputs["Subsurface Radius"].default_value = (0.8, 0.4, 0.25)
    bsdf.inputs["Subsurface Scale"].default_value = 0.012
    bsdf.inputs["Roughness"].default_value = 0.6
    bsdf.inputs["Specular IOR Level"].default_value = 0.36
    # fine pore bump
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 900.0
    noise.inputs["Detail"].default_value = 4.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def simple_material(name, color, roughness=0.4, metallic=0.0, alpha=1.0, ior_level=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = roughness
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Specular IOR Level"].default_value = ior_level
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "DITHERED"
    return m


# ---------------------------------------------------------------- mesh helpers
def make_mesh(name, verts_bl, faces, uvs=None, fuv=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts_bl.tolist(), [], faces)
    if uvs is not None and fuv is not None:
        uvl = me.uv_layers.new(name="UVMap")
        flat = np.array([uvs[i] if i >= 0 else (0, 0) for f in fuv for i in f], float)
        uvl.data.foreach_set("uv", flat.ravel())
    if smooth:
        me.shade_smooth()
    me.validate()
    return me


def add_shape_keys(ob, basis_bl, keys_bl, eps=1e-6):
    """keys_bl: name -> full vertex array (Blender coords). Only keys that move are added."""
    added = []
    for name, co in keys_bl.items():
        if np.abs(co - basis_bl).max() < eps:
            continue
        if ob.data.shape_keys is None:
            ob.shape_key_add(name="Basis", from_mix=False)
        k = ob.shape_key_add(name=name, from_mix=False)
        k.data.foreach_set("co", co.astype(np.float32).ravel())
        k.value = 0.0  # Blender 5 creates new keys at 1.0
        k.slider_max = 1.5
        added.append(name)
    return added


def assign_weights(ob, bone_names, W, threshold=1e-3):
    """W: (n_verts, n_bones) dense weights."""
    W = np.where(W < threshold, 0, W)
    s = W.sum(1, keepdims=True)
    W = np.divide(W, s, out=np.zeros_like(W), where=s > 0)
    for j, b in enumerate(bone_names):
        nz = np.nonzero(W[:, j])[0]
        if len(nz) == 0:
            continue
        vg = ob.vertex_groups.new(name=b)
        for w in np.unique(np.round(W[nz, j], 3)):
            sel = nz[np.round(W[nz, j], 3) == w]
            vg.add(sel.tolist(), float(w), "REPLACE")


# ---------------------------------------------------------------- the builder
def build_human(spec, rig="game_engine", collection=None, subdiv=1):
    """Build one character. Returns the armature object (parent of all meshes)."""
    base = Base.get()
    cid = spec["id"]
    coll = collection or bpy.context.scene.collection
    c = shaped_coords(spec)                      # MakeHuman units, all verts
    n = len(c)
    units = unit_deltas(spec, n)
    c_bl = to_bl(c)
    ground = c_bl[base.body_idx, 2].min()

    # --- rig
    rj = json.load(open(os.path.join(DATA, "rigs", "standard", f"rig.{rig}.json")))
    wj = json.load(open(os.path.join(DATA, "rigs", "standard", f"weights.{rig}.json")))["weights"]

    def jpos(e):
        if e["strategy"] == "CUBE":
            return c_bl[sorted(base.group_verts[e["cube_name"]])].mean(0)
        if e["strategy"] == "MEAN":
            return c_bl[e["vertex_indices"]].mean(0)
        if e["strategy"] == "VERTEX":
            return c_bl[e["vertex_index"]]
        return np.array(e["default_position"])
    arm_data = bpy.data.armatures.new(f"{cid}_rig")
    arm = bpy.data.objects.new(cid, arm_data)
    coll.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for bn, b in rj.items():
        eb = arm_data.edit_bones.new(bn)
        eb.head, eb.tail = jpos(b["head"]), jpos(b["tail"])
        if (eb.tail - eb.head).length < 1e-4:
            eb.tail = eb.head + np.array([0, 0, 0.02])
        eb.roll = b.get("roll", 0)
    for bn, b in rj.items():
        if b.get("parent"):
            arm_data.edit_bones[bn].parent = arm_data.edit_bones[b["parent"]]
            arm_data.edit_bones[bn].use_connect = b.get("use_connect", False)
    bpy.ops.object.mode_set(mode="OBJECT")
    arm_data.display_type = "STICK"
    arm.show_in_front = True
    bone_names = list(rj.keys())
    Wbody = np.zeros((n, len(bone_names)), np.float32)
    for j, bn in enumerate(bone_names):
        for vi, w in wj.get(bn, []):
            Wbody[int(vi), j] = w

    def finish(ob, W=None, sub=0):
        coll.objects.link(ob)
        ob.parent = arm
        if W is not None:
            assign_weights(ob, bone_names, W)
            md = ob.modifiers.new("Armature", "ARMATURE")
            md.object = arm
        if sub:
            sd = ob.modifiers.new("Subdivision", "SUBSURF")
            sd.levels, sd.render_levels = 0, sub
        return ob

    # --- clothes first (they decide which body faces to hide)
    proxies = []
    for kind, name in spec.get("clothes", []):
        proxies.append((kind, name))
    hidden = set()
    clos = []
    for kind, name in proxies:
        clo = read_mhclo(find_asset(kind, name, ".mhclo"))
        hidden.update(clo["delete"].tolist())
        clos.append((kind, name, clo))

    # --- body
    keep = [k for k, f in enumerate(base.body_faces) if not hidden.intersection(f)]
    used = sorted({v for k in keep for v in base.body_faces[k]})
    remap = {v: i for i, v in enumerate(used)}
    faces = [[remap[v] for v in base.body_faces[k]] for k in keep]
    fuv = [base.body_fuv[k] for k in keep]
    used = np.array(used)
    me = make_mesh(f"{cid}_body", c_bl[used], faces, base.vt, fuv)
    body = bpy.data.objects.new(f"{cid}_body", me)
    me.materials.append(skin_material(f"{cid}_skin", spec))
    finish(body, Wbody[used], subdiv)
    keys = {u: to_bl(c + d)[used] for u, d in units.items()}
    body["face_units"] = add_shape_keys(body, c_bl[used], keys)

    # --- eyes, brows, lashes, teeth, tongue, hair, clothes
    face_parts = [("eyes", "high-poly", None), ("eyebrows", spec.get("eyebrows", "eyebrow001"), None),
                  ("eyelashes", spec.get("eyelashes", "eyelashes01"), None), ("teeth", "teeth_base", None),
                  ("tongue", "tongue01", None)]
    if spec.get("hair"):
        face_parts.append(("hair", spec["hair"], None))
    parts = [(k, nm, read_mhclo(find_asset(k, nm, ".mhclo"))) for k, nm, _ in face_parts] + clos
    objs = {}
    for kind, name, clo in parts:
        o = read_obj(clo["obj"])
        co = fit(clo, c)
        co_bl = to_bl(co)
        pme = make_mesh(f"{cid}_{name}", co_bl, o["f"], o["vt"], o["fuv"])
        ob = bpy.data.objects.new(f"{cid}_{name}", pme)
        W = np.einsum("nk,nkb->nb", clo["w"], Wbody[clo["idx"]])
        mat = part_material(cid, kind, name, clo, spec)
        pme.materials.append(mat)
        finish(ob, W, subdiv if kind == "clothes" else 0)
        pkeys = {u: to_bl(fit(clo, c + d)) for u, d in units.items()}
        add_shape_keys(ob, co_bl, pkeys, eps=2e-5)
        objs[name] = ob
    # stand on the ground
    arm.location.z = -ground
    arm["aiec_character"] = cid
    arm["spec"] = json.dumps(spec, ensure_ascii=False)
    return arm


def part_material(cid, kind, name, clo, spec):
    mat = clo["material"]
    if kind == "eyes":
        path = os.path.join(ASSETS, "eyes", "materials", spec.get("eye_color", "brown") + ".mhmat")
        return material_from_mhmat(f"{cid}_eyes", path, roughness=0.08, spec=0.9, normal_strength=0.0,
                                   tint=(0.16, 0.09, 0.05), tint_mix=0.35, value=0.85, alpha_clip=0.5)
    if kind == "hair":
        return material_from_mhmat(f"{cid}_hair", mat, roughness=0.62, tint=spec.get("hair_color"),
                                   tint_mix=1.0 if spec.get("hair_color") else 0, spec=0.3, normal_strength=0.5)
    if kind in ("eyebrows", "eyelashes"):
        return material_from_mhmat(f"{cid}_{kind}", mat, roughness=0.5, tint=spec.get("brow_color", (0.05, 0.04, 0.035)))
    if kind == "teeth":
        return simple_material(f"{cid}_teeth", (0.8, 0.76, 0.68), roughness=0.25)
    if kind == "tongue":
        return simple_material(f"{cid}_tongue", (0.45, 0.12, 0.12), roughness=0.35)
    tint = spec.get("tints", {}).get(name)
    rough = 0.35 if name.startswith("shoes") else 0.78
    return material_from_mhmat(f"{cid}_{name}", mat, roughness=rough, tint=tint, tint_mix=1.0 if tint else 0,
                               sheen=0.25 if not name.startswith("shoes") else 0, spec=0.3, normal_strength=0.8)
