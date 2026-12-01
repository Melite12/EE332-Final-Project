import cv2
import numpy as np
from skimage import measure
import pyvista as pv


humeral_path = "C:/Users/kgpar/OneDrive/Documents/ee332/EE332-Final-Project/humeral_jpg/"
c1_path = "C:/Users/kgpar/OneDrive/Documents/ee332/EE332-Final-Project/c1_jpg/"
head_path = "C:/Users/kgpar/OneDrive/Documents/ee332/EE332-Final-Project/head_jpg/"

humeral_path_MD = r"C:\Users\manas\OneDrive - Northwestern University\Northwestern\Quarters\Fall 2026\EE332\EE332-Final-Project\humeral_jpg/"
c1_path_MD = r"C:\Users\manas\OneDrive - Northwestern University\Northwestern\Quarters\Fall 2026\EE332\EE332-Final-Project\c1_jpg/"
head_path_MD = r"C:\Users\manas\OneDrive - Northwestern University\Northwestern\Quarters\Fall 2026\EE332\EE332-Final-Project\head_jpg/"
corey_path =  "C:/Users/kgpar/OneDrive/Documents/ee332/EE332-Final-Project/corey_jpg/"
slices = []
filepath = str(corey_path)+ str(254) + str(466) + ".jpg"
img_for_shape = cv2.imread(filepath, cv2.IMREAD_GRAYSCALE)
x = img_for_shape.shape[1]
y = img_for_shape.shape[0]
print(x,y)
# segmentation - divide image from background + edge detection - use only edges as inputs

def preprocessing(filepath, method):
    img = cv2.imread(filepath, cv2.IMREAD_GRAYSCALE)
    
    # cv2.imshow('New Image', img)
    # cv2.waitKey(0) 
    # cv2.destroyAllWindows()
    if img is not None:
        if (img.shape) != (512, 512):
            print(img.shape)
            print(filepath)
        img = img[0:x, 0:y]

        if method == 'c':
            img_blur = cv2.GaussianBlur(img, (3, 3), 0)
            edges = cv2.Canny(img, 96, 48)
            slice = edges

        elif method  == 's':
            # apply blurring filter 
            img_blur = cv2.GaussianBlur(img, (11, 11), 0)

            
            filter = cv2.createCLAHE(40, [8,8])
            clahe_img	= filter.apply(img_blur)

            # sobel edge detection

            sobel_edgesx = cv2.Sobel(img_blur, cv2.CV_64F, 1, 0, 5)
            sobel_edgesy = cv2.Sobel(img_blur, cv2.CV_64F, 0, 1, 5)

            magnitude = cv2.magnitude(sobel_edgesx, sobel_edgesy)
            m_scaled = cv2.convertScaleAbs(magnitude)

            # thresholding
            threshold = 100
        

            edges_map = m_scaled > threshold 

            edges =cv2.convertScaleAbs(edges_map * 255)

            # close the gaps 
            kernel = np.ones([5,5])

            edges_closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
            slice = edges_closed
        elif method == 't':
            #pure thresholding

            # set segmentation threshold
            threshold = 100
            filter = cv2.createCLAHE(40, [8,8])
            clahe_img	= filter.apply(img)

            # cv2.imshow('New Image', clahe_img)
            # cv2.waitKey(0) 
            # cv2.destroyAllWindows()

            edges_map = img > threshold 
            
            
            edges = cv2.convertScaleAbs(edges_map * 255)
            
            # cv2.imshow('no preprocessing edges', edges)
            # cv2.waitKey(0) 
            # cv2.destroyAllWindows()
            slice = edges

        return slice

def volume(slices):

    #remove none slices
    clean_slices = [x for x in slices if x is not None]
    # create 3D volume from set of images
    volume = np.stack(clean_slices, axis=0)

    # turn into mesh, adjust first value in spacing for Z scaling 
    verts, faces, normals, values = measure.marching_cubes(volume, level=127, spacing=(1.0, 1.0, 1.0))
    # MD Question -> don't completely understand the 1,1,1 but shouldn't it be different for head vs humerus vs c1?

    # reformat mesh for renderer 
    faces_pv = np.hstack([np.full((faces.shape[0], 1), 3), faces]).astype(np.int64)
    mesh = pv.PolyData(verts, faces_pv)
    
    # render
    plotter = pv.Plotter()
    plotter.add_mesh(mesh, color="ivory", smooth_shading=True)
    plotter.add_axes()
    plotter.show()


#preprocessing function (method, img)
    #return processed slice

# create volume function (slices list, )

# volume = np.stack(slices, axis=0)



def main():
    slices = []

    # head has range 1-234, c1 has 1-47, humerus has 1-102, Corey has 466-567
    for ii in range(1, 47):
        filenum = str(ii).zfill(4)
        # filepath = str(humeral_path) + "hum" + filenum + ".jpg"
        # filepath_head = str(head_path_MD)+"VHFCT1mm-Head ("+str(ii)+").jpg"
        # filepath = str(corey_path)+ str(254) + str(ii) + ".jpg"
        filepath = str(c1_path) + "c1_" + filenum + ".jpg"
        # print(filepath)
        filepath_humeral = str(humeral_path_MD)+"hum"+filenum+".jpg"
        filepath_c1 = str(c1_path_MD)+"c1_"+filenum+".jpg"
        slice = preprocessing(filepath_head, 'c')
        slices.append(slice)

    volume(slices)

if __name__ == "__main__":
    main()


# add light source 

# 3d render 