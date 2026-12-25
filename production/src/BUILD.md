# Building the Mercedes-Benz W116 collection

The generator builds all nine vehicles in a fresh directory. The workshop ID is 900000116. The installable game files are on the game-900000116 branch, inside the folder with that ID.

## Requirements

Use Linux with Python 3.12, NumPy, Pillow with DDS support, SciPy, OpenCV, trimesh, manifold3d, fast-simplification 0.2.0, g++ with C++17 support, Cairo and librsvg. The wheel and hardware functions used from Automotive-Lab are included alongside the generator. The saved wheel measurements are in wheel_detail.json.

## Game models

Run these commands from the repository root in a fresh output folder.

```bash
mkdir w116-output && cd w116-output
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 python3 ../production/src/build.py
```

The main mesh and distant mesh use the same bonnet profile. The upper front wings share the outer row of the bonnet surface. Each lens runs from the radiator at u=0 to the amber indicator at u=1. The front light origins in pack.json follow the inboard reflectors. Body panel geometry is defined in hood.py and saloon.py. The painted lens pattern is defined in art.py.

The build also creates OBJ masters, vector paint artwork, an interior for each wheelbase and a view sheet for each vehicle. Only the game files belong inside the workshop folder. Leave production and scene outside the install.

## 280 SE studio scene

Open production/Blender/W116-280-SE.blend in Blender 4.3. The scene includes the camera, lighting and packed texture. It uses the eighth paint finish and the 3D interior behind transparent glass. The game uses the interior rendered into the window panels. To rebuild the scene, run the following commands from w116-output after building the vehicles.

```bash
PYTHONPATH="$PWD/../production/src" python3 ../production/Blender/export.py
blender --factory-startup -b -P ../production/Blender/studio.py -- 1800 32 Studio save
```
