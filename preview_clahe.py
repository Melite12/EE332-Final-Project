from pathlib import Path

import cv2
import matplotlib.pyplot as plt


SLICE_NUMBERS = (40, 80, 120, 160, 200)
HEAD_DIR = Path(__file__).resolve().parent / "head_jpg"


def main():
    clahe = cv2.createCLAHE(clipLimit=40, tileGridSize=(8, 8))
    fig, axes = plt.subplots(2, len(SLICE_NUMBERS), figsize=(14, 6), squeeze=False)

    for column, number in enumerate(SLICE_NUMBERS):
        path = HEAD_DIR / f"VHFCT1mm-Head ({number}).jpg"
        original = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        if original is None:
            raise FileNotFoundError(f"Could not read CT slice: {path}")

        # Use the same blur and CLAHE settings as method 's' in ssd.py.
        blurred = cv2.GaussianBlur(original, (11, 11), 0)
        enhanced = clahe.apply(blurred)

        axes[0, column].set_title(f"Slice {number}")
        for ax, image in zip(axes[:, column], (original, enhanced)):
            ax.imshow(image, cmap="gray", vmin=0, vmax=255)
            ax.set_frame_on(False)
            ax.set_xticks([])
            ax.set_yticks([])

    axes[0, 0].set_ylabel("Original")
    axes[1, 0].set_ylabel("Gaussian blur + CLAHE")
    fig.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
