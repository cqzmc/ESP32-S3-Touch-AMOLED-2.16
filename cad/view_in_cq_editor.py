"""Open AnnieBaby Concept C v4.2 assembly in CQ-Editor (press F5 to run).

Shows all 9 CadQuery B-Rep mechanical parts (including split cyan shoe soles) + the Blender 5.2 sculpted soft-vinyl hair wig!
"""
import sys
from pathlib import Path
from OCP.StlAPI import StlAPI_Reader
from OCP.TopoDS import TopoDS_Shape
import cadquery as cq

CAD_DIR = Path(__file__).resolve().parent
if str(CAD_DIR) not in sys.path:
    sys.path.insert(0, str(CAD_DIR))

from common import PARAMS, head_to_world, make_factory_device_dummy
from build_all import build_all_parts, PART_COLOR_KEY

COLORS = PARAMS["colors_rgb"]
_, assembled_world, _, hair_local_stl, _ = build_all_parts(rebuild_hair=False)

for name, shp in assembled_world.items():
    r, g, b = COLORS[PART_COLOR_KEY[name]]
    show_object(shp, name=name, options={"color": (int(r * 255), int(g * 255), int(b * 255))})

# Load Blender 5.2 sculpted hair STL into CQ-Editor transformed to world coords
reader = StlAPI_Reader()
h_topo = TopoDS_Shape()
if reader.Read(h_topo, str(hair_local_stl)):
    h_world = head_to_world(cq.Shape.cast(h_topo))
    show_object(h_world, name="03_hair_crown_white", options={"color": (242, 244, 247)})

dev_world = head_to_world(make_factory_device_dummy())
show_object(dev_world, name="REF_Waveshare_2_16_Encased", options={"color": (225, 228, 232), "alpha": 0.45})
