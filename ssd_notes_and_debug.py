import cv2
import numpy as np


filepath = "C:/Users/kgpar/OneDrive/Documents/ee332/EE332-Final-Project/humeral_jpg/hum0064.jpg"

img = cv2.imread(filepath, cv2.IMREAD_GRAYSCALE)

cv2.imshow('New Image', img)
cv2.waitKey(0) 
cv2.destroyAllWindows()


num_bins = 256
bins = np.zeros(num_bins)



def HistoEqualization(img_in):
    img_out = img_in.copy()

    img_in = cv2.convertScaleAbs(img_in)
    for rows in range(img_in.shape[0]-1):
        for cols in range(img_in.shape[1]-1):
            # if img_in[rows, cols] != 0:
            #     print(img_in[rows,cols])
            bins[int(img_in[rows,cols])] += 1

    #print(bins)
    sum = 0
    mass = np.zeros(num_bins)
    for b in range(num_bins):
        sum+=bins[b]
        mass[b] = int(sum * img_in.shape[0]*img_in.shape[1]/65025/256)

    

    print(mass)
    for rows in range(img_in.shape[0]-1):
            for cols in range(img_in.shape[1]-1):
                img_out[rows, cols] = mass[int(img_in[rows,cols])]
    
    
    return img_out

def Lighting_equalize(img_in):
    img_out = img_in.copy()
    
    return img_out

new_img = HistoEqualization(img)
cv2.imshow('New Image', new_img)
cv2.waitKey(0) 
cv2.destroyAllWindows()


# try contrast limited histogram equalization 
filter = cv2.createCLAHE(40, [8,8])
img_out	= filter.apply(img)
cv2.imshow('CLAHE', img_out)
cv2.waitKey(0) 
cv2.destroyAllWindows()

# segmentation - divide image from background


# edge detection - use only edges as inputs

edges = cv2.Canny(img, 240, 160)

def preprocessing(filepath, method):
    img = cv2.imread(filepath, cv2.IMREAD_GRAYSCALE)
    if method == 'c':

        edges = cv2.Canny(img, 240, 160)
        slice = edges

    elif method  == 's':
        # apply blurring filter 
        img_blur = cv2.GaussianBlur(img, (11, 11), 0)

        
        # sobel edge detection

        sobel_edgesx = cv2.Sobel(img_blur, cv2.CV_64F, 1, 0, 5)
        sobel_edgesy = cv2.Sobel(img_blur, cv2.CV_64F, 0, 1, 5)

        magnitude = cv2.magnitude(sobel_edgesx, sobel_edgesy)
        m_scaled = cv2.convertScaleAbs(magnitude)

        # thresholding
        threshold = 75

        edges_map = img_blur > threshold 

        edges =cv2.convertScaleAbs(edges_map * 255)

        # close the gaps 
        kernel = np.ones([5,5])

        edges_closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
        slice = edges_closed

    return slice

# thresholding - if above certain value, count as edge, if not, make background. use opening/closing to clean it up 

# try blurring image first 
img_blur = cv2.GaussianBlur(img, (3,3), 0)

edges = cv2.Canny(img_blur, 200, 100)

cv2.imshow('canny edges', edges)
cv2.waitKey(0) 
cv2.destroyAllWindows()

# try using sobel edge detection first

filter = cv2.createCLAHE(40, [8,8])
clahe_img	= filter.apply(img_blur)
cv2.imshow('CLAHE', clahe_img)
cv2.waitKey(0) 
cv2.destroyAllWindows()


sobel_edgesx = cv2.Sobel(clahe_img, cv2.CV_64F, 1, 0, 5)
sobel_edgesy = cv2.Sobel(clahe_img, cv2.CV_64F, 0, 1, 5)

magnitude = cv2.magnitude(sobel_edgesx, sobel_edgesy)
m_scaled = cv2.convertScaleAbs(magnitude)


# try roberts cross 
roberts_window_x = np.array([[1,0], [0,-1]])
roberts_window_y = np.array([[0,1], [-1,0]])
gradx = cv2.filter2D(img_blur, cv2.CV_32F, roberts_window_x)
grady = cv2.filter2D(img_blur, cv2.CV_32F, roberts_window_y)

gradx = gradx.astype(np.float32)
grady = grady.astype(np.float32)

mag = cv2.magnitude(gradx, grady)
mag_norm = cv2.convertScaleAbs(mag)


cv2.imshow('sobel', m_scaled)
cv2.waitKey(0) 
cv2.destroyAllWindows()

#try other edge finding algorithms = sobel, roberts cross etc

threshold = 100

edges_map = m_scaled > threshold 

edges =cv2.convertScaleAbs(edges_map * 255)

# close the gaps 
kernel = np.ones([5,5])
edges_closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)

cv2.imshow('sobel + clahe edges', edges_closed)
cv2.waitKey(0) 
cv2.destroyAllWindows()


# literally just a threshold value
threshold = 80

filter = cv2.createCLAHE(40, [8,8])
clahe_img	= filter.apply(img)
        

edges_map = clahe_img > threshold 
        
edges =cv2.convertScaleAbs(edges_map * 255)
        
cv2.imshow('only clahe edges', edges)
cv2.waitKey(0) 
cv2.destroyAllWindows()
slice = edges

min = 255
for x in range(img.shape[0]):
    for y in range(img.shape[1]):
        if img[x,y] < min:
            min = img[x,y]

print(min)


# TRY LABELLING BODIES - REMOVE TABLE 

#if img > thresh = 255, else if < thresh = 0 
#opening and closing 


#preprocessing function (method, img)
    #return processed slice


# create volume function (slices list, )

# volume = np.stack(slices, axis=0)
#turn into mesh 
# reformat 
# render



# add light source 

# 3d render 


# consider using opencv SFM library (image from camera motion), turns into 3d render 
# def volume(slices):

#     # create 3D volume from set of images
#     volume = np.stack(slices, axis=0)

#     # turn into mesh, adjust first value in spacing for Z scaling 

#     verts, faces, normals, values = measure.marching_cubes(volume, level=127, spacing=(1.0, 1.0, 1.0))

#     # reformat mesh for renderer 
#     faces_pv = np.hstack([np.full((faces.shape[0], 1), 3), faces]).astype(np.int64)
#     mesh = pv.PolyData(verts, faces_pv)
    
#     # render
#     plotter = pv.Plotter()
#     plotter.add_mesh(mesh, color="ivory", smooth_shading=True)
#     plotter.add_axes()
#     plotter.show()


