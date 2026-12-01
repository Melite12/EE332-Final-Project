import argparse
from pathlib import Path
import pyvista as pv
from vtkmodules.vtkIOImage import vtkDICOMImageReader
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction

# Scan settings
DEFAULT_SCAN = "c1"
SCAN_FOLDERS = ("c1", "head", "humeral1")
USE_GRAYSCALE = False

# Raw Path
humeral_path_MD = r"C:\Users\manas\OneDrive - Northwestern University\Northwestern\Quarters\Fall 2026\EE332\EE332-Final-Project\humeral1/"
c1_path_MD = r"C:\Users\manas\OneDrive - Northwestern University\Northwestern\Quarters\Fall 2026\EE332\EE332-Final-Project\c1/"
head_path_MD = r"C:\Users\manas\OneDrive - Northwestern University\Northwestern\Quarters\Fall 2026\EE332\EE332-Final-Project\head/"

# Step 1: Load the DCM into 3D image
def convert_3D(path) -> pv.ImageData:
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
def show_volume(volume: pv.ImageData, scan: str) -> None:
    plotter = pv.Plotter(title=f"VRT - {scan}")
    plotter.set_background("black")
    actor = plotter.add_volume(
        volume,
        cmap="gray",
        opacity="sigmoid",
        blending="composite",
        mapper="smart",
        opacity_unit_distance=1.0,
        shade=False,
        show_scalar_bar=False,
    )

    if not USE_GRAYSCALE:
        min_hu, max_hu = volume.get_data_range()
        white_curve = vtkColorTransferFunction()
        white_curve.AddRGBPoint(min_hu, 1.0, 1.0, 1.0)
        white_curve.AddRGBPoint(max_hu, 1.0, 1.0, 1.0)
        actor.prop.SetColor(white_curve)

    actor.prop.interpolation_type = "linear"
    plotter.show()


def main() -> None:

    # Parser allow you to add argument when you run vrt.py, py vrt.py head/c1/humeral1
    parser = argparse.ArgumentParser(description="Render a CT Scan with VRT")
    parser.add_argument("input", nargs="?", choices=SCAN_FOLDERS, default=DEFAULT_SCAN)
    input = parser.parse_args().scan

    # This creates folder path automatically (don't need to use hardcoded value)
    folder = Path(__file__).resolve().parent / input
    
    img_3D = convert_3D(folder)
    spacing = tuple(round(value, 3) for value in volume.spacing)
    min_hu, max_hu = volume.get_data_range()
    print(
        f"Scan: {scan}\nDimensions (x, y, z): {volume.dimensions}\n"
        f"Spacing (mm): {spacing}\nHU range: {min_hu:g} to {max_hu:g}",
        flush=True,
    )
    show_volume(volume, scan)


if __name__ == "__main__":
    main()
