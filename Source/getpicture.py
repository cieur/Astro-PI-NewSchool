"""

Library to capture a picture from camera.
If camera exist, it is used else the picture is read from the disc

**It include 2 class:**
    * class struct_picture to save image data
    * class picture_camera to get image from camera if exist or read from file (for simulation) 

"""

# -*- coding: utf-8 -*-
__author__ = "NANCY, ARTHUR, MATHIS, MATTHEW"
__copyright__ = "Copyright 2025/2026, NewSchool College"
__credits__ = ["NANCY", "ARTHUR", "MATHIS", "MATTHEW"]
__license__ = "GPL"
__version__ = "1.0.1"
__maintainer__ = "NewSchool College"
__email__ = "astropi.newschool2025@free.fr"
__status__ = "Development" #"Production"


from datetime import datetime
import cv2
import os
from logzero import logger
import numpy as np
import mathlib

class struct_picture:
    """
    It is a class to save image data 
        * name:str
        
        * time:float
        
        * latitude:str
        
        * longitude:str
        
        * keypoints=[]
        
        * descriptors=[]

    """
    #:Name of image file in disc
    name:str
    #:Time of the picture
    time:float
    #:Latitude of the picture
    latitude:str
    #:Longitude of the picture
    longitude:str
    #:Characteristic points (used for image comparison)
    keypoints=[]
    #:Characteristic descriptors (used for image comparison)
    descriptors=[]
    
    def __convert_to_cv(self,image_1):
        """
        :Description: (internal) read a file in the disc
            transform to gray
            and convert it in CV format
        
        :param str image_1: name of the image file in jpg format to be convert
        
        :Returns: image_1_cv(CV): image in CV format
            
        """
        image_1_cv = cv2.imread(image_1)
        image_1_cv = cv2.cvtColor(image_1_cv, cv2.COLOR_BGR2GRAY) #convert to gray
        image_1_cv = cv2.resize(image_1_cv,(4056,3040),interpolation=cv2.INTER_LINEAR)
        return image_1_cv

    # Description: (internal) calculate features for 2 pictures
    #
    # input
    #   image_name picture name to be analysed

    #   feature_number nb max of features to be used
    #
    # output
    #   keypoints_1, descriptors_1, key point with descriptors of pictures
    #
    def __calculate_features(self,image_name, feature_number):
        """
        :Description: (internal) calculate features for 2 pictures
        
        :param str image_name: name of the image file in jpg format to be analyse
        :param int feature_number: numbre of points to be identified
        
        :Returns:
            - keypoints_1([]):
              characteristic points (used for image comparison)
        
            - descriptors_1([]):
              characteristic descriptors (used for image comparison)
                    
        """
        logger.info(f"__calculate_features(image_name:{image_name},feature_number:{feature_number})")
        image_1_cv=self.__convert_to_cv(image_name)
        # Initiate ORB detector
        orb = cv2.ORB.create(nfeatures = feature_number)
        # find the keypoints with ORB
        keypoints_1 = orb.detect(image_1_cv, None)

        # compute the descriptors with ORB
        keypoints_1, descriptors_1 = orb.compute(image_1_cv, keypoints_1)
        """
        sift = cv2.SIFT_create()
        keypoints_1 = sift.detect(image_1_cv,None)
        keypoints_1, descriptors_1 = sift.detectAndCompute(image_1_cv,keypoints_1)"""
        logger.info("EXIT __calculate_features")
        return keypoints_1, descriptors_1
    
    # inistalisation of an element
    def __init__(self, name,pict_time,latitude,longitude):
        self.name=name
        self.time=pict_time
        self.latitude=latitude
        self.longitude=longitude
        self.keypoints, self.descriptors = self.__calculate_features(name,1000)
        vals="name:{}, pict_time:{}, latitude:{}, longitude:{},rayon_iss:{}\n".format(self.name,self.time,self.latitude,self.longitude,mathlib.rayon_iss)
        self.file_image = open("image.txt", 'at',encoding="utf-8")
        self.file_image.write(str(vals))
        self.file_image.close()


class picture_camera:
    """
    It is a class to get image from camera.
    If camera exist, it is used else the picture is read from the disc (for simulation)
    
    """
    #: folder to save or read picture file
    current_folder=""
    #: numero of last picture used
    num_last_picture=0
    #: - True if a camera is found
    #: - False for read picture from disc (for simulation)
    with_camera=False 
    try:
        # initialisation with a camera (on ISS)
        from picamzero import Camera
        cam = Camera()        
        cam.resolution = (4056,3040)
        with_camera = True
        logger.warning("With Camera")
    except ImportError:
        # initialisation withOut camara
        with_camera = False
        logger.warning("WithOut Camera")
    except:
        logger.error("Impossible to declare camera")

    try:
        from exif import Image
        logger.warning("exif Used")
        
        def get_info_image(self,filename):
            """
            :Description: retrieve the informations on a picture
            
            :param str filename: name of the file to be read on the disc
            
            :Returns:
                - time(str):
                  time of the image
              
                - latitude(str):
                  latitude of the image
              
                - longitude(str):
                  longitude of the image
                            
            """
            logger.info(f"get_Info_Image({filename})")
            GPS_latitudeRef=""
            GPS_latitude=""
            GPS_longitudeRef=""
            GPS_longitude=""
            with open(filename, 'rb') as image_file:
                img = self.Image(image_file)
                time_str = img.get("datetime_original")
                GPS_latitudeRef=img.get("gps_latitude_ref")
                GPS_latitude=img.get("gps_latitude")
                GPS_longitudeRef=img.get("gps_longitude_ref")
                GPS_longitude=img.get("gps_longitude")
                if GPS_latitudeRef==None:
                    GPS_latitudeRef=""
                if GPS_latitude==None:
                    GPS_latitude=""
                if GPS_longitudeRef==None:
                    GPS_longitudeRef=""
                if GPS_longitude==None:
                    GPS_longitude=""
            time = datetime.strptime(time_str, '%Y:%m:%d %H:%M:%S')
            epoch_time = datetime(1970, 1, 1)
            delta_time = (time - epoch_time)
            latitude=self.get_DMS(GPS_latitudeRef,GPS_latitude)
            longitude=self.get_DMS(GPS_longitudeRef,GPS_longitude)
            logger.info(f"Exit get_Info_Image ==> {time},Latitude:{latitude},Longitude:{longitude}")
            return delta_time.total_seconds(), latitude, longitude
    except ImportError:
        import exifread
        logger.warning("exifread Used")

        def get_info_image(self,filename):
            """
            :Description: retreive the information on a picture
            
            :param str filename: name of the file to be read on the disc
            
            :Returns: 
                - time(str):
                  time of the image
              
                - latitude(str):
                  latitude of the image
              
                - longitude(str):
                  longitude of the image
                            
            """
            logger.info(f"get_Info_Image({filename})")
            GPS_latitudeRef=""
            GPS_latitude=""
            GPS_longitudeRef=""
            GPS_longitude=""
            with open(filename, "rb") as file_handle:
                tags = self.exifread.process_file(file_handle)
                time_str = tags["Image DateTime"].values
                if "GPS GPSLatitudeRef" in tags: 
                    GPS_latitudeRef = tags["GPS GPSLatitudeRef"].values
                if "GPS GPSLatitude" in tags: 
                    GPS_latitude = tags["GPS GPSLatitude"].values
                if "GPS GPSLongitudeRef" in tags: 
                    GPS_longitudeRef = tags["GPS GPSLongitudeRef"].values
                if "GPS GPSLongitude" in tags: 
                    GPS_longitude = tags["GPS GPSLongitude"].values
            time = datetime.strptime(time_str, '%Y:%m:%d %H:%M:%S')
            epoch_time = datetime(1970, 1, 1)
            delta_time = (time - epoch_time)
            latitude=self.get_DMS(GPS_latitudeRef,GPS_latitude)
            longitude=self.get_DMS(GPS_longitudeRef,GPS_longitude)
            logger.info(f"Exit get_Info_Image ==> {time},Latitude:{latitude},Longitude:{longitude}")
            return delta_time.total_seconds(),latitude,longitude
    except Exception as e:
        logger.error(f"Impossible to declare get_info_image : {e}")

    # Description: convert coordonne in degre minute second
    #
    # input
    #     reference (S/N; E/W)
    #     coordone 
    #
    # output
    #     coordone in degree minute second
    #
    def get_DMS(self,ref,coord):
        """
        :Description: convert coordinate in degree minute second
        
        :param str ref: reference (S/N; E/W)
        :param str coordinate: coordinate
        
        :Returns: coordinate(str): in degree minute second
                        
        """
        logger.info(f"getDMS({ref},{coord})")
        if coord=="" or ref=="": #if bad input data
            return 0
        coordExit=float(coord[0]) + float(coord[1])/60.0 + float(coord[2])/3600.0
        if ref== 'S' or ref== 'W': coordExit=-coordExit
        logger.info(f"EXIT get_DMS {coordExit}")
        return coordExit

    # Description: constructor
    #
    # input
    #     folder to manage picture
    #
    # output
    #
    def __init__(self,folder):
        """
        :Description: constructor
        
        :param str folder: folder to save or read file picture  
        """
        logger.info(f"initBaseImage(folder:{folder}")
        self.current_folder=folder
        if not self.with_camera: # case of simulation withOut camera
            self.list_file_in_folder=os.listdir(self.current_folder) #get the list of file in the folder
            self.list_file_in_folder.sort()
        self.num_last_picture=0 #set to 1st picture
        logger.info("EXIT initBaseImage")

    def get_next_picture(self):
        """
        :Description: take a picture or get the next picture in folder depending if camera exist
        
        :Returns: image_data(struct_picture): picture captured or read on disc
                        
        """
        try:
            logger.info("get_next_picture()")
            if self.with_camera:
                file_name="NewSchool_"+str(self.num_last_picture)+".jpg"
                logger.info(f"Take Picture:{file_name}")
                if mathlib.iss!=None:
                    point = mathlib.iss.coordinates() #ISS coordinates
                    logger.info(f"iss.coodinates={point}")
                    coordinates = (point.latitude.signed_dms(), point.longitude.signed_dms())
                else:
                    coordinates=(0,0)
                self.cam.still_size = (4056,3040)
                self.cam.take_photo(file_name,coordinates) #take the picture
                self.num_last_picture+=1
                image_time, image_latitude, image_longitude =self.get_info_image(file_name)
                Image_data=struct_picture(file_name,image_time,image_latitude,image_longitude)
                #remove some pictures (max 42 after 10 mn) 
                if ((int(self.num_last_picture/3))*3)!=self.num_last_picture: #remode 1 pictures on 3
                    os.remove(file_name)
            else:
                if self.num_last_picture>len(self.list_file_in_folder):
                    logger.info("Exit get_next_picture() No Picture available")
                    return None 
                CurrentFile=self.list_file_in_folder[self.num_last_picture]
                file_name=self.current_folder+"/"+ CurrentFile
                image_time, image_latitude, image_longitude =self.get_info_image(file_name)
                Image_data=struct_picture(file_name,image_time,image_latitude,image_longitude)
                self.num_last_picture+=1      
            logger.info(f"Exit get_next_picture ==> {Image_data.name}, {Image_data.time}, {Image_data.latitude}, {Image_data.longitude}")
            return Image_data
        except:
            logger.warning("Error in TRY on get_next_picture")
            return None
        return None
        
    def end_cam(self):
        """
        :Description: Close camera
                        
        """        
        self.num_last_picture=999
        