# Building the W116 collection

Use Linux with Python 3, NumPy, Pillow with DDS support, a C++17 compiler (g++) and librsvg with Cairo. The source directory is self-contained. From the unpacked project root, run the following in a terminal using a fresh output folder.

```bash
mkdir w116-output && cd w116-output
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 python3 ../production/src/build.py
```

The generator produces the game files, model masters and views. The blue 280 SE example is a separate render of finish 7. The supplied game ZIP has one top-level folder named 900000116 and excludes the production directory, source and README.

## Cabin and studio

The interior model in src/cabin.py is rendered into four window panels by bake.cpp. These are stored in the game textures to keep the game geometry compact. The studio version uses the 3D interior itself behind transparent glass.

Open production/Blender/W116-280-SE.blend with Blender 4.3 or later. The geometry, camera and packed texture are included. The scene uses finish 7 and studio materials. To regenerate the inspection scene after a build, make a new working folder containing the two Blender scripts, copy the source to src and the generated game files to pack inside it. Run the following in this folder.

```bash
python3 export.py
blender --factory-startup -b -P studio.py -- 1800 128 W116-Studio-Render save
```

For the blue finish on the 280 SE select the eighth paint in the game. The studio and game renderers use different lighting. The last two panels of each multi-view sheet show the distant mesh. The source and install ZIP contain no reference model or reference preview.
