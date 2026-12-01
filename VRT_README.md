# Volume Rendering Technique (VRT)

Use this guide to write [vrt.py](vrt.py). The script takes one folder of original CT DICOM slices and displays a volume you can rotate. The 3D grid stores CT intensities in Hounsfield units (HU). VRT draws a 2D image from that grid for each camera view. In the existing [SSD script](ssd.py), marching cubes builds a triangle surface from a processed stack. For VRT, give the renderer the intensity grid itself and use opacity to control which intensity ranges show up. [Blum et al., “Volume rendering technique”](https://doi.org/10.1016/j.diii.2020.09.008) · [Project copy of the paper](<1-s2.0-S2211568420302254-main (1).pdf>)

```text
DICOM series → 3D grid of HU values → color and opacity curves → volume render
```

## 1. Load the DICOM volume

1. Use **one series folder** at a time. Near the top of `vrt.py`, set `scan = "c1"` and build the folder path with `Path(__file__).resolve().parent / scan` so it works from any working directory. The same `scan` setting selects the opacity curve in step 3.
2. Import `vtkDICOMImageReader` from `vtkmodules.vtkIOImage`. Create the reader, pass the folder as a string to `reader.SetDirectoryName(...)`, call `reader.Update()`, and wrap `reader.GetOutput()` with `pyvista.wrap(...)`. This gives you a PyVista `ImageData` with the slice stack, voxel spacing, and a scalar intensity at each grid point. [VTK DICOM reader](https://vtk.org/doc/nightly/html/classvtkDICOMImageReader.html)
3. Print `volume.dimensions`, `volume.spacing`, and `volume.get_data_range()` before rendering. Check the results against the table below. The reader applies the DICOM intensity rescale for these scans, so its output is already in HU. For C1, the rescale is `HU = stored_value × 1 − 1000`. Use the reader output as-is. The JPEG converter remaps each slice to 8-bit display brightness, so use the original DICOM folder for a curve defined in HU. [DICOM rescale definition](https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.8.2.html) · [JPEG converter](dcm_to_jpg.py)

| DICOM folder | Grid dimensions `(x, y, z)` | Grid spacing `(x, y, z)` in mm | Nominal slice thickness | HU range |
|---|---|---|---|---|
| `c1` | `(512, 512, 47)` | `(0.352, 0.352, 0.5)` | 0.5 mm | −1000 to 2102 |
| `humeral1` | `(512, 512, 102)` | `(0.352, 0.352, 0.5)` | 1.1 mm | −1000 to 2323 |
| `head` | `(512, 512, 234)` | `(1.0, 1.0, 1.0)` | 1.0 mm | −1024 to 3063 |

**Why 0.5 mm for the humerus?** Grid spacing uses the distance between slice centers. The humerus slices are 1.1 mm thick and centered 0.5 mm apart, so adjacent reconstructions share some information. Keep all 102 slices and retain that 0.5 mm center spacing. The two 0.352 mm distances come from the DICOM `PixelSpacing` field within each image. Use the `ImageData` directly to carry those distances into the renderer. [DICOM image geometry](https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.7.6.2.html) · [ISB C1 scan](https://isbweb.org/data/vsj/c1/) · [ISB humerus scan](https://isbweb.org/data/vsj/humeral/)

## 2. Render white on a black background

Create a `pyvista.Plotter()`, call `plotter.set_background("black")`, and set `use_grayscale = False` for the first pass. Call `plotter.add_volume(volume, ...)` with the options below and store the returned volume actor. [PyVista volume rendering](https://docs.pyvista.org/api/plotting/_autosummary/pyvista.plotter.add_volume)

| Option | Starting value |
|---|---|
| `cmap` | `"gray"` as the base map for the later grayscale pass |
| `opacity` | `"sigmoid"` for a first visible result |
| `blending` | `"composite"` to blend samples in depth order |
| `mapper` | `"smart"` to let VTK choose the rendering backend |
| `opacity_unit_distance` | `1.0` so the opacity curve refers to 1 mm of travel through the volume |
| `shade` | `False` to keep lighting off while testing the transfer functions |
| `show_scalar_bar` | `False` while experimenting with custom opacity |

When `use_grayscale` is `False`, give the whole HU range the same white color.

1. Import `vtkColorTransferFunction` from `vtkmodules.vtkRenderingCore` and create `white_curve`.
2. Get the minimum and maximum HU from `volume.get_data_range()`. Call `white_curve.AddRGBPoint(min_hu, 1.0, 1.0, 1.0)` and add the same white RGB values at `max_hu`. Interpolating between two white endpoints gives white at every HU.
3. Call `actor.prop.SetColor(white_curve)` after `add_volume()` and before `show()`. This sets the sample colors for the first pass. [VTK color transfer function](https://vtk.org/doc/nightly/html/classvtkColorTransferFunction.html) · [VTK CT rendering example](https://examples.vtk.org/site/Cxx/VolumeRendering/FixedPointVolumeRayCastMapperCT/)

Set `actor.prop.interpolation_type = "linear"`, then call `plotter.show()` and rotate the volume. With the constant white map and lighting off, a fully transparent ray shows the black background, a partly opaque ray looks gray, and a nearly opaque ray looks white. In the 3D grid, linear sampling blends up to eight surrounding values, the trilinear extension of the bilinear interpolation used in CLAHE. [PyVista volume properties](https://docs.pyvista.org/api/plotting/_autosummary/pyvista.plotting.volume_property.volumeproperty) · [VTK Book, Chapter 7](https://book.vtk.org/en/latest/VTKBook/07Chapter7.html)

## 3. Set an editable opacity curve for each scan

Put this dictionary next to the `scan` setting in `vrt.py`. Each row contains four `(HU, opacity)` points. All three rows start with the C1 example so you can tune each scan from the same starting point.

```python
#              Start rising   Start plateau  Start falling  End falling
opacity_points = {
    "c1":       [(100, 0.00),  (600, 0.60),   (2200, 0.60),  (3000, 0.00)],
    "humeral1": [(100, 0.00),  (600, 0.60),   (2200, 0.60),  (3000, 0.00)],
    "head":     [(100, 0.00),  (600, 0.60),   (2200, 0.60),  (3000, 0.00)],
}
```

To tune a scan, set `scan` to its folder name and edit that row. Keep the HU values in strictly increasing order and opacity between `0` and `1`. Keep the middle two opacity values equal for a flat plateau.

- **Start falling** is the third point’s HU. Lower it to start fading dense samples sooner.
- **End falling** is the fourth point’s HU. Move it closer to the third point for a steeper drop. With the last opacity at `0.00`, samples at and above that endpoint are transparent.
- To see the falloff in a scan, put its start below the scan’s maximum HU. C1 tops out at 2102 HU, so the example’s falloff starting at 2200 HU has no effect there. To keep the plateau through the densest samples, place the start at or above the scan’s maximum HU. [3D Slicer’s CT-Bone preset](https://github.com/Slicer/Slicer/blob/main/Modules/Loadable/VolumeRendering/Resources/presets.xml)

Import `vtkPiecewiseFunction` from `vtkmodules.vtkCommonDataModel`. Apply the chosen curve **after** `add_volume()` and **before** `show()`. VTK connects consecutive points with straight lines and uses the endpoint opacity outside the curve’s HU range by default. [VTK piecewise functions](https://vtk.org/doc/nightly/html/classvtkPiecewiseFunction.html) · [VTK volume properties](https://vtk.org/doc/nightly/html/classvtkVolumeProperty.html)

```python
points = opacity_points[scan]
print(f"{scan} opacity points (HU, opacity): {points}")

curve = vtkPiecewiseFunction()
for hu, opacity in points:
    curve.AddPoint(hu, opacity)
actor.prop.SetScalarOpacity(curve)
```

## 4. Switch to HU-based grayscale

Once the white-on-black render shows the bone as intended, set `use_grayscale = True` and rerun. That skips the white override and uses the `cmap="gray"` setting from `add_volume()`. Keep applying the same custom opacity curve. Now the sample's HU controls both its shade of gray and its opacity. Compare the two renders from the same camera angle with the black background and `shade=False` in both. [PyVista opacity mappings](https://docs.pyvista.org/examples/02-plot/volume_rendering.html#opacity-mappings)

Grayscale sets the sample's color. The separate `shade` setting controls how light affects the volume. After comparing the two color maps, you can try `shade=True` to see how lighting changes the appearance of the bone. [PyVista volume properties](https://docs.pyvista.org/api/plotting/_autosummary/pyvista.plotting.volume_property.volumeproperty)

## 5. What happens inside the renderer

1. For each screen pixel, cast a ray from the camera through the volume.
2. Step along the ray in physical space. Interpolate the CT intensity at each sample position, then use that HU to look up color and opacity. The ray step and the distance between original slices are separate quantities.
3. Blend the samples in depth order. In front-to-back compositing, start with black accumulated color `C` and full remaining visibility `T = 1`. For each sample with color `c` and effective opacity `α`, add `T × α × c` to `C`, then multiply `T` by `(1 − α)`. If the near sample has opacity `0.25`, a sample behind it with opacity `0.70` contributes with weight `0.75 × 0.70 = 0.525`. The renderer adjusts opacity for the actual sample distance using the reference distance set in step 2. [VTK Book, Chapter 7](https://book.vtk.org/en/latest/VTKBook/07Chapter7.html#image-order-volume-rendering) · [PyVista opacity unit distance](https://docs.pyvista.org/api/plotting/_autosummary/pyvista.plotting.volume_property.volumeproperty.opacity_unit_distance)

PyVista and VTK handle these three rendering operations. Your script sets up the **volume, the transfer function, and the viewer**. Rotation changes the paths through the grid, so the apparent opacity can change even while each HU still maps to the same color and opacity.

## 6. Check your implementation

- Run `python vrt.py` with your project’s Python environment selected. Begin with C1 and check the printed geometry and HU range before looking at the image.
- Confirm that the white-on-black sigmoid preview displays and rotates. After applying the custom curve, confirm the printed scan and points match the row you edited. For the starting curve, `curve.GetValue(350)` should return about `0.30`, and `curve.GetValue(2600)` should also return about `0.30`, halfway down the falling ramp. Once you edit the curve, check the midpoint of the new falling ramp and compare the renders from the same camera angle.
- Compare the grayscale pass at the same camera angle. You should see brightness change while those opacity checks still give the same values.
- If faint bone disappears, try moving the rising ramp toward lower HU. If background material becomes prominent, move that ramp higher. A scanner support with HU similar to the bone can be handled separately by cropping the volume.
- Set `scan` to `"humeral1"` and then `"head"`. For each, compare the printed spacing and dimensions against the table and confirm the script selected the corresponding opacity points.
