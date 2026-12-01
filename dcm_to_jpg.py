

import os
import numpy as np
import pydicom
from PIL import Image

INPUT_DIR = "C:/Users/kgpar/OneDrive/Documents/ee332/EE332-Final-Project/corey/2543"
OUTPUT_DIR = "C:/Users/kgpar/OneDrive/Documents/ee332/EE332-Final-Project/corey_jpg"

os.makedirs(OUTPUT_DIR, exist_ok=True)

for f in os.listdir(INPUT_DIR):
    if not f.lower().endswith(".dcm"):
        continue

    try:
        path = os.path.join(INPUT_DIR, f)
        ds = pydicom.dcmread(path, force=True)

        # read img size from dcm details 
        img = np.frombuffer(ds.PixelData, dtype=np.uint16)
        img = img.reshape(ds.Rows, ds.Columns)

        img = img.astype(np.float32)

        slope = float(ds.get("RescaleSlope", 1))
        intercept = float(ds.get("RescaleIntercept", 0))

        img = img * slope + intercept

        #scale intensities from 0-255
        p1 = np.percentile(img, 1)
        p99 = np.percentile(img, 99)

        img = np.clip(img, p1, p99)
        img = ((img - p1) / (p99 - p1) * 255).astype(np.uint8)

        #save reformatted image
        outfile = os.path.join(
            OUTPUT_DIR,
            os.path.splitext(f)[0] + ".jpg"
        )

        Image.fromarray(img).save(outfile, quality=95)

        print(f"Converted {f}")

    except Exception as e:
        print(f"Failed {f}: {e}")