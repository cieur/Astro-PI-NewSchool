"""

library to analyse pictures for calculate speed

**It include  class:**
    * class caculate_img to calculate speed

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



from logzero import logger
import cv2
import math
import mathlib

class caculate_img:
    """
    it is a class to to calculate image speed
        * Ground_Sampling_Distance:float


    """
    
    Ground_Sampling_Distance=12648.0
    
    def __calculate_GSD(self):
        """
        :Description: (internal) calculate Ground Sampling Distance using ISS elevation
        
          formula:
          
          h – Height [meters]
          
          IMGw – Image width [pixels]
          
          IMGh – Image height [pixels]
          
          F – Focal length [mm]
          
          Sw – Sensor width [mm]
          
        
          GSD= h*Sw / F*IMGw
          
        """        
        


        Sw=6.2868
        IMGw=4056.
        F=5.
        self.Ground_Sampling_Distance=Sw *(mathlib.iss_elevation*100.) / (F*IMGw)
        logger.info(f"GSD calcul:{self.Ground_Sampling_Distance}")
        if self.Ground_Sampling_Distance -5000 >12648.0 or self.Ground_Sampling_Distance +5000 <12648.0 : #remove in case of bad calcul
            self.Ground_Sampling_Distance=12648.0
        logger.info(f"GSD:{self.Ground_Sampling_Distance}")
    

    def __calculate_matches(self,descriptors_1, descriptors_2):
        """
        :Description: (internal) identify the matches between 2 pictures
        
        :param [] descriptors_1: descriptors of 1st pictures
        :param [] descriptors_2: descriptors of 2nd pictures
        
        :Returns: matches([]): list of match of 2 pictures
            
        """        
        logger.info("__calculate_matches()")        
        brute_force = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        matches = brute_force.match(descriptors_1, descriptors_2)
        matches = sorted(matches, key=lambda x: x.distance)
        logger.info("EXIT __calculate_matches()")
        return matches

    # Description: (internal) for debuguage display matches between 2 picture 
    #
    # **********************
    # * Do NOT USED IN ISS *
    # **********************
    #
    # input
    #
    # output
    #
    def __display_matches(self,image_1,  image_2,  matches):
        logger.info(f"__display_matches({image_1.name})")

        match_img = cv2.drawMatches(image_1.cv, image_1.keypoints, image_2.cv, image_2.keypoints, matches[:100], None)
        resize = cv2.resize(match_img, (1600,600), interpolation = cv2.INTER_AREA)
        cv2.imwrite(image_1.name+"2.jpg", resize)
        #cv2.imshow('matches', resize)
        #cv2.waitKey(0)
        #cv2.destroyWindow('matches')

    def __found_matches(self,image_1,image_2):
        """
        :Description: (internal) found matches between 2 pictures
        
        :param struct_picture image_1: 1st pictures to be analyse
        :param struct_picture image_2: 2nd pictures to be analyse
        
        :Returns: 
            - keypoints_1([]):
              list of origin point in picture_1

            - keypoints_2([]):
              list of destination point in picture_2

            - matches([]): 
              list of match of 2 pictures
            
        """        
        logger.info("__found_matches()")
        keypoints_1= image_1.keypoints
        keypoints_2= image_2.keypoints
        descriptors_1= image_1.descriptors
        descriptors_2 = image_2.descriptors
        matches = self.__calculate_matches(descriptors_1, descriptors_2) # Match descriptors
        # self.__display_matches(image_1,  image_1,  matches) # for debug OONLY
        logger.info("EXIT __found_matches()")
        return keypoints_1, keypoints_2, matches


    def __find_matching_coordinates(self,keypoints_1, keypoints_2, matches):
        """
        :Description: (internal) found coordinate of match of 2 pictures
        
        :param [] keypoints_1: list of origin point in picture_1
        :param [] keypoints_2: list of origin point in picture_1
        
        :Returns: 
            - coordinates_1([]):
              list of coordinate points in origin

            - coordinates_2([]):
              list of coordinate points in destination
            
        """   
        coordinates_1 = []
        coordinates_2 = []
        for match in matches:
            image_1_idx = match.queryIdx
            image_2_idx = match.trainIdx
            (x1,y1) = keypoints_1[image_1_idx].pt
            (x2,y2) = keypoints_2[image_2_idx].pt
            coordinates_1.append((x1,y1))
            coordinates_2.append((x2,y2))
        return coordinates_1, coordinates_2

    # Description: found mean between to range of a 2 liste of coordinate
    #
    # input
    #   coordinates_1, coordinates_2 of 2 match pictures
    #
    # output
    #   mean of range between 2 pictures
    #
    def __calculate_mean_range(self,coordinates_1, coordinates_2):
        """
        :Description: (internal) found mean between to range of a 2 lists of coordinate
        
        :param [] coordinates_1: list of coordinate points in origin
        :param [] coordinates_2: list of coordinate points in destination
        
        :Returns: range(float) mean range 
            
        """   
        logger.info("__calculate_mean_range()")
        all_range=[]
        angle=[]
        
        merged_coordinates = list(zip(coordinates_1, coordinates_2))
        for coordinate in merged_coordinates: # Calculate the medium angle
            x_difference = coordinate[0][0] - coordinate[1][0]
            y_difference = coordinate[0][1] - coordinate[1][1]
            if abs(x_difference) > 0.00001 and abs(y_difference)>0.00001: #check for remove unavailability data
                angle.append(math.atan(x_difference/y_difference))        
        mean_angle=abs(mathlib.mean(angle))
        std_Dev=abs(mathlib.standard_deviation(angle))
        logger.info(f"mean angle:{mean_angle}")
        logger.info(f"standard deviation:{std_Dev}")

        for coordinate in merged_coordinates:
            x_difference = coordinate[0][0] - coordinate[1][0]
            y_difference = coordinate[0][1] - coordinate[1][1]
            if abs(x_difference) > 0.00001 and abs(y_difference)>0.00001: #check for remove unavailability data
                current_angle=abs(math.atan(x_difference/y_difference))
                if (mean_angle-std_Dev<current_angle) and (current_angle<mean_angle+std_Dev):
                    range = math.hypot(x_difference, y_difference)
                    all_range.append(range)
       
        logger.info(f"EXIT __calculate_mean_range({mathlib.mean(all_range)})")
        return mathlib.mean(all_range)


    def __calculate_speed_in_kmps(self,mean_range, GSD, time_delta):
        """
        :Description: (internal) calculate speed
        
        :param float mean_range: mean of range between 2 pictures
        :param float GSD: GSD Ground Sampling Distance
        :param float time_delta: time_delta time between 2 pictures
        
        
        :Returns: current_speed(float) estimate speed of ISS
            
        """   
        logger.info(f"__calculate_speed_in_kmps({mean_range},{GSD},{time_delta})")
        range = mean_range * GSD / 100000.0
        logger.info(f"range: {range}")
        logger.info(f"time: {abs(time_delta)}")
        current_speed = range / abs(time_delta)
        logger.info(f"speed {current_speed}")
        return current_speed

    # Description: calculate ISS speed between 2 pictures
    #
    # input
    #   image_1,image_2 to be compare in "struct_picture" format
    #
    # output
    #   speed in km/s
    #
    def calculate_speed(self,image_1,image_2):
        """
        :Description: calculate ISS speed between 2 pictures
        
        :param struct_picture image_1: 1st pictures to be analyse
        :param struct_picture image_2: 2nd pictures to be analyse
        
        
        :Returns: current_speed(float) estimate speed of ISS
            
        """   
        try:
            if image_1==0 or image_2==0: # check if image exist
                return 0
            logger.info(f"calcul_speed(image1:{image_1.name},image2:{image_2.name})")
            time_delta=abs(image_2.time-image_1.time)
            self.__calculate_GSD()
            keypoints_1, keypoints_2, matches=self.__found_matches(image_1,image_2)
            coordinates_1, coordinates_2 = self.__find_matching_coordinates(keypoints_1, keypoints_2, matches)
            mean_range = self.__calculate_mean_range(coordinates_1, coordinates_2)
            current_speed = self.__calculate_speed_in_kmps(mean_range, self.Ground_Sampling_Distance , time_delta)+mathlib.iss_speed_correction_earth_rotation
            logger.info(f"Exit calcul_speed({image_1.name},{image_2.name}) => speed {current_speed}")
        except:
            current_speed=0
            logger.warning("Error in TRY on calculate_speed")
        return current_speed
