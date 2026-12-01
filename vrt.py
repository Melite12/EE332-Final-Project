import argparse
from pathlib import Path
import pyvista as pv
from vtkmodules.vtkCommonDataModel import vtkPiecewiseFunction
from vtkmodules.vtkIOImage import vtkDICOMImageReader
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction

# Scan settings
DEFAULT_SCAN = "c1"
USE_GRAYSCALE = True

# Opacity points (HU, opacity)
Opacity = {
    "c1": [(-350, 0.00), (100, 0.7), (2200, 0.70), (3000, 0.00)],
        # reduced start point, bone is kept but can see some table
        # the 0.7 stays till max of c1 HU (around 2000)
    "head": [(-100, 0.00), (2900, 0.60), (3000, 0.60), (3100, 0.00)],
    "humeral1": [(-400, 0.00), (-200, 0.70), (2200, 0.70), (3000, 0.00)],
        # below 400, the surface just under bone starts showing
        # brought startup closer to see more of the top of the bones
        # the falling range is still outside the range of values encompassed
}

# Raw Path
humeral_path_MD = r"C:\Users\manas\OneDrive - Northwestern University\Northwestern\Quarters\Fall 2026\EE332\EE332-Final-Project\humeral1/"
c1_path_MD = r"C:\Users\manas\OneDrive - Northwestern University\Northwestern\Quarters\Fall 2026\EE332\EE332-Final-Project\c1/"
head_path_MD = r"C:\Users\manas\OneDrive - Northwestern University\Northwestern\Quarters\Fall 2026\EE332\EE332-Final-Project\head/"

# Step 1: Load the DCM into 3D image
def convert_3D(folder: str) -> pv.ImageData:
    # the :str and ->pv.ImageData are type hints, not requirements

    # converted DCM images in folder into a 3D image
        # just stacks each slice on top of each other
        # uses metadata to understand spacing, convert values to HU units
    reader = vtkDICOMImageReader()
    reader.SetDirectoryName(str(folder))
    reader.Update()

    # VTKimage -> pyvista (I used VTK because this is done so easily)
    img_3D = pv.wrap(reader.GetOutput())
    return img_3D 


# Step 2: Render white on a black background
def show_volume(volume: pv.ImageData, folder: str) -> None:
    
    plotter = pv.Plotter(title=f"VRT - {folder}")
    plotter.set_background("black")
    actor = plotter.add_volume(
        volume,
        cmap="gray",        # assigns different color based on HU
        blending="composite",   # combining samples in depth order using opacity
        mapper="smart",         # just about processing (doesn't change the appearance)
        opacity_unit_distance=1.0, # the base unit which the opacity works on 
        shade=False,             # adds lighting effect which means you can see ridges and bones so much better
        show_scalar_bar=False,
    )

    # reverse the gray in add_volume and makes it all white
    if not USE_GRAYSCALE:
        min_hu, max_hu = volume.get_data_range()
        white_curve = vtkColorTransferFunction()
        white_curve.AddRGBPoint(min_hu, 1.0, 1.0, 1.0)
        white_curve.AddRGBPoint(max_hu, 1.0, 1.0, 1.0)
        actor.prop.SetColor(white_curve)

    actor.prop.interpolation_type = "linear"

    # Step 3: Apply the selected scan's opacity curve
    scan = Path(folder).name
    points = Opacity[scan]
    print(f"{scan} opacity points (HU, opacity): {points}", flush=True)
    curve = vtkPiecewiseFunction()
    for hu, opacity in points:
        curve.AddPoint(hu, opacity)
    actor.prop.SetScalarOpacity(curve) # this sets how Hu turns into opacity (trapezoidal with my setup)

    plotter.show()


def main() -> None:

    # Parser allow you to add argument when you run vrt.py, py vrt.py head/c1/humeral1
    parser = argparse.ArgumentParser(description="Render a CT Scan with VRT")
    parser.add_argument("input", nargs="?", choices=Opacity, default=DEFAULT_SCAN)
    input = parser.parse_args().input

    # This creates folder path automatically (don't need to use hardcoded value)
    folder = Path(__file__).resolve().parent / input
    
    img_3D = convert_3D(folder)

    # MetaData about our img_3D
        # Spacing = space between each voxel (x,y,z)
        # min_hu and max_hu is the houghfield unit for the voxels (used in VRT to set opacity / determine muscle or bone or tissue)
    # spacing = tuple(round(value, 3) for value in img_3D.spacing)
    # min_hu, max_hu = volume.get_data_range()
    # print(
    #     f"Scan: {scan}\nDimensions (x, y, z): {volume.dimensions}\n"
    #     f"Spacing (mm): {spacing}\nHU range: {min_hu:g} to {max_hu:g}",
    #     flush=True,
    # )
    show_volume(img_3D, folder)


if __name__ == "__main__":
    main()
