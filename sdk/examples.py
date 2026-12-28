"""Editable native Blender sources for the two Loaded creator examples.
Run in Blender with --background --factory-startup --python examples.py -- <output-folder>.
Objects stay separate for editing. Only the already exported models ship in scene packages.
"""
import math
from pathlib import Path
import sys
import bpy

pi = math.pi


def paint(name, hexcode, metal=0.05, gloss=.4, glow=0):
    def linear(x):
        s = int(x, 16) / 255
        return ((s+.055)/1.055)**2.4 if s > .04045 else s/12.92
    rgb = tuple(linear(hexcode[i:i+2]) for i in (0, 2, 4)) + (1,)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = rgb
    p = m.node_tree.nodes.get('Principled BSDF').inputs
    p['Base Color'].default_value = rgb
    p['Roughness'].default_value = gloss
    p['Metallic'].default_value = metal
    if glow:
        p['Emission Color'].default_value = rgb
        p['Emission Strength'].default_value = glow
    return m


def shape(name, at, mat, dims, bevel=0, tilt=(0,0,0), style='box'):
    if style == 'box':
        bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    elif style == 'oval':
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=.5, location=at)
    else:
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=.5, depth=1, location=at)
    o = bpy.context.object
    o.name = name
    o.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = tilt
    o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new('Rolled edge', 'BEVEL')
        b.width = bevel
        b.segments = 3
        b.harden_normals = True
        o.modifiers.new('Surface', 'WEIGHTED_NORMAL')
    return o


def hull(name, mat, rings):
    """Each cross section is a rounded rectangle with its own centre and taper."""
    vs, fs, n = [], [], 20
    for z,w,d,r,cy in rings:
        for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for k in range(5):
                a = (j + k/4) * pi/2
                vs.append((sx*(w/2-r)+r*math.cos(a),cy+sy*(d/2-r)+r*math.sin(a),z))
    for i in range(len(rings)-1):
        for k in range(n):
            a,b = i*n+k, i*n+((k+1)%n)
            fs.append((a,b,b+n,a+n))
    fs.extend([tuple(range(n))[::-1],tuple(range(len(vs)-n,len(vs)))])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vs, [], fs)
    mesh.materials.append(mat)
    o = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(o)
    return o


def joint(name, point, members):
    """A rigid pivot works in the static GLB export, without a skin or animation clip."""
    o = bpy.data.objects.new(name,None)
    o.location = point
    bpy.context.collection.objects.link(o)
    for child in members:
        child.parent = o
        child.location -= o.location
    return o


def pilot():
    # A little harbour surveyor. Forward is -Y, so the eyes face the camera at turn 4.
    ink = paint('Midnight seals','14142c')
    shadow = paint('Deep sea','11364c')
    jade = paint('Petrol enamel','008893')
    mint = paint('Sea glass','24ddc3')
    bone = paint('Ivory ceramic','fff0ca')
    amber = paint('Tangerine','ff7829')
    brass = paint('Brushed gold','ffb744',.36)
    face = paint('Smoked glass','092139',.2,.16)
    eye = paint('Beacon','97ffeb',0,.2,1.15)
    for s in (-1,1):
        x=s*.152
        side = 'L' if s < 0 else 'R'
        old = set(bpy.context.scene.objects)
        shape('Boot tread',(x,-.036,.051),ink,(.26,.344,.102),.042)
        shape('Shoe',(x,-.055,.131),jade,(.249,.321,.15),.057)
        shape('Toe cap',(x,-.145,.142),mint,(.248,.178,.135),.051)
        shape('Ankle',(x,.02,.252),shadow,(.148,.165,.235),.04)
        shape('Cuff',(x,.02,.24),brass,(.2,.2,.076),.024)
        shin = joint('LS_Knee_'+side,(x,0,.23),set(bpy.context.scene.objects)-old)
        old = set(bpy.context.scene.objects)
        shape('Knee guard',(x,-.08,.319),bone,(.168,.105,.13),.042)
        joint('LS_Hip_'+side,(x,0,.371),(set(bpy.context.scene.objects)-old)|{shin})
    hull('Boiler suit',ink,[(.314,.405,.28,.07,0),(.369,.514,.359,.10,0),(.53,.51,.355,.115,0)])
    hull('Armour',jade,[(.42,.477,.34,.09,0),(.68,.572,.414,.12,0),(.74,.489,.34,.1,0)])
    shape('Backpack shell',(0,.225,.571),shadow,(.414,.182,.332),.056)
    shape('Backpack latch',(0,.307,.567),amber,(.27,.063,.184),.028)
    for s in (-1,1):
        shape('Harness',(s*.173,-.185,.57),mint,(.066,.05,.264),.018,(-.14,0,0))
        old = set(bpy.context.scene.objects)
        shape('Shoulder',(s*.324,.008,.659),ink,(.197,.24,.235),.075,(0,-s*.26,0))
        shape('Sleeve',(s*.353,0,.622),amber,(.196,.226,.217),.072,(0,-s*.26,0))
        shape('Wrist',(s*.39,-.012,.516),ink,(.142,.162,.15),.041)
        shape('Glove',(s*.388,-.056,.427),bone,(.187,.22,.188),.066,(.24,0,0))
        shape('Thumb',(s*.329,-.134,.452),brass,(.087,.099,.105),.036)
        joint('LS_Shoulder_'+('L' if s < 0 else 'R'),(s*.324,0,.67),set(bpy.context.scene.objects)-old)
    shape('Instrument rim',(0,-.207,.58),ink,(.23,.067,.186),.032)
    shape('Instrument',(0,-.244,.58),brass,(.16,.033,.097),.015)
    shape('Collar',(0,0,.746),ink,(.54,.466,.108),.04,style='cyl')
    hull('Life ring',amber,[(.704,.57,.477,.174,0),(.743,.648,.53,.178,0),(.817,.579,.5,.19,0)])
    hull('Helmet gasket',ink,[(.79,.566,.474,.19,0),(.844,.764,.626,.221,0),(.98,.791,.662,.216,0)])
    hull('Helmet',mint,[(.847,.738,.62,.208,0),(.924,.821,.654,.224,0),(1.21,.821,.663,.228,0),
                         (1.31,.756,.627,.232,0),(1.373,.652,.555,.23,0),(1.4,.495,.418,.201,0)])
    shape('Visor surround',(0,-.185,1.086),ink,(.821,.435,.45),.18)
    shape('Curved lens',(0,-.228,1.088),face,(.766,.418,.393),.158)
    for s in (-1,1):
        shape('Signal eye',(s*.148,-.437,1.078),eye,(.081,.042,.164),.02)
        shape('Ear seal',(s*.4,.018,1.075),ink,(.313,.313,.131),.028,(0,pi/2,0),'cyl')
        shape('Earphone',(s*.451,.018,1.075),bone,(.252,.252,.086),.026,(0,pi/2,0),'cyl')
        shape('Dial',(s*.493,.018,1.075),amber,(.142,.142,.033),.012,(0,pi/2,0),'cyl')
        shape('Rear vent',(s*.131,.332,1.068),shadow,(.151,.025,.046),.011)
    shape('Reflection',(-.191,-.404,1.211),jade,(.152,.022,.029),.008,(0,.18,0))
    shape('Crest',(0,-.09,1.364),bone,(.113,.431,.079),.033)
    shape('Aerial base',(-.233,.046,1.374),shadow,(.13,.13,.083),.019,style='cyl')
    shape('Aerial',(-.258,.046,1.465),ink,(.04,.04,.17),.009,(0,-.26,0),'cyl')
    shape('Signal lamp',(-.286,.046,1.553),amber,(.146,.146,.146),style='oval')


def seat():
    # A reading chair with a curved shell, channelled velvet and brass skirting.
    dark = paint('Deep plum','210e2d')
    wine = paint('Black cherry','561340')
    mulberry = paint('Mulberry velvet','aa1f54')
    ruby = paint('Crushed velvet','de3761')
    piping = paint('Silk cord','ff805f')
    walnut = paint('Oiled wood','732d2d')
    gold = paint('Brass','e99739',.42,.29)
    for s in (-1,1):
        for t in (-1,1):
            at = (s*.35,t*.327,.094)
            shape('Walnut foot',at,walnut,(.096,.102,.158),.017,(t*.145,-s*.18,0))
            shape('Ferrule',(s*.362,t*.339,.032),gold,(.103,.106,.055),.012,(t*.145,-s*.18,0))
    hull('Skirt',dark,[(.134,.815,.83,.08,0),(.205,.923,.88,.115,0),(.308,.94,.9,.13,0)])
    hull('Gold fillet',gold,[(.183,.922,.878,.115,0),(.217,.951,.894,.121,0)])
    hull('Shell',wine,[(.21,.946,.896,.121,0),(.344,.969,.924,.134,0),(.419,.918,.867,.122,.019)])
    old = set(bpy.context.scene.objects)
    hull('Back frame',dark,[(.279,.87,.186,.065,.32),(.843,.948,.181,.082,.36),
                            (.952,.891,.167,.073,.377),(1.01,.697,.146,.069,.388)])
    hull('Upholstered back',mulberry,[(.318,.86,.19,.075,.334),(.848,.93,.194,.087,.364),
                                      (.941,.861,.171,.077,.387),(.995,.679,.154,.074,.395)])
    for i in range(-2,3):
        z=.969-.024*i*i
        shape('Channel',(i*.154,.267,.406+(z-.406)*.5),ruby if i%2==0 else mulberry,
              (.176,.202,z-.406),.083,(-.14,.028*i,0))
        shape('Button',(i*.154,.164,.649-.012*i*i),gold,(.038,.027,.038),style='oval')
    joint('LS_SeatBack',(0,0,0),set(bpy.context.scene.objects)-old)
    for s in (-1,1):
        old = set(bpy.context.scene.objects)
        shape('Wing',(s*.398,.235,.615),wine,(.154,.332,.598),.072,(-.22,-s*.06,0))
        shape('Side bolster',(s*.397,-.052,.432),mulberry,(.186,.756,.348),.084,(-.066,0,0))
        shape('Piping',(s*.397,-.077,.558),piping,(.191,.734,.099),.048,(-.098,0,0))
        shape('Armrest',(s*.397,-.072,.589),ruby,(.191,.734,.122),.057,(-.098,0,0))
        shape('Brass stud',(s*.397,-.431,.413),gold,(.068,.034,.068),style='oval')
        joint('LS_Seat'+('Left' if s < 0 else 'Right'),(0,0,0),set(bpy.context.scene.objects)-old)
    shape('Deep seam',(0,-.103,.356),dark,(.687,.739,.137),.062)
    shape('Cord',(0,-.105,.398),piping,(.683,.748,.087),.042)
    shape('Seat',(0,-.101,.424),ruby,(.68,.743,.138),.067,(-.041,0,0))


if __name__ == '__main__':
    destination = Path(sys.argv[sys.argv.index('--')+1]).resolve()
    destination.mkdir(exist_ok=True)
    for name, make in (('skipper',pilot),('velvet',seat)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        make()
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.export_scene.gltf(filepath=str(destination/(name+'.glb')),export_format='GLB',
                                  export_yup=True,export_apply=True,export_animations=False,
                                  export_skins=False,export_morph=False,export_cameras=False,
                                  export_lights=False,export_extras=False)
