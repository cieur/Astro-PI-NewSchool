"""
Library to analyse 2 pictures for calculate speed
      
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


from math import sin, cos, pi, atan2, sqrt
from logzero import logger
import mathlib

class coordinate_data:
    #: latitude
    latitude:float
    #: longitude
    longitude:float
    #: time to capture
    coord_time:int
    #: ISS rayon durig the capture data
    rayon_iss:float
    #: Speed Earth durig the capture data
    Speed_earth:float
    
    # inistalisation of an element
    def __init__(self, latitude,longitude,coord_time,rayon_iss,Speed_earth):
        """

        :Description: Constructor to coordinate_data
        
        :param float latitude: latitude of point 
        :param float longitude: longitude of point 
        :param float coord_time: time of point 
        :param float Speed_earth: Speed Earth durig the capture data
        
        """
        self.latitude=latitude
        self.longitude=longitude
        self.coord_time=coord_time
        self.rayon_iss=rayon_iss
        self.Speed_earth=Speed_earth

def __deg2rad(dd):
    """

    :Description: Convert angle "degree" to "radians"
    
    """
    return dd/180*pi

def __rangeGPS(latA, longA, latB, longB,rayon_iss):
    """
    :Description: calculate the range between 2 points on earth (formula Thaddeus Vincenty)

    :param float latA: latitude of point A
    :param float longA: longitute of point A
    :param float latB: latitude of point B
    :param float longB: longitute of point B
    :param float rayon_iss: ISS rayon

    :returns: range based on between 2 points

    """
    # haversine formula
    logger.info(f"__distanceGPS(latA:{latA}, longA:{longA}, latB:{latB}, longB:{longB})")

    dlon = longB - longA
    dlat = latB - latA
    a = (sin(dlat/2))**2 + cos(latA) * cos(latB) * (sin(dlon/2))**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    rangeISS = rayon_iss * c    
    logger.info(f"EXIT __rangeGPS:{rangeISS}")
    return rangeISS
    

def calcul_speed_coordinate(point1,point2):
    """

    :Description: calculate the speed from 2 GPS coordinate and time

    :param coordinate_data point1: origine point 
    :param coordinate_data point2: destination point

    :returns: speed based on information in image_1 and image_2 (0 if error)

    """
    try:
         
        logger.info(f"calcul_speed_coordinate(point1:{point1}),point2:{point2})")
        rangeISS=__rangeGPS(__deg2rad(point1.latitude),__deg2rad(point1.longitude),
                                __deg2rad(point2.latitude),__deg2rad(point2.longitude),point1.rayon_iss)
        current_speed = rangeISS / abs(point1.coord_time-point2.coord_time)
        current_speed =point1.Speed_earth+(current_speed/1000)  # converti en km
        logger.info(f"EXIT calcul_speed_coordinate speed:{current_speed}, range:{rangeISS}")
    except:
        current_speed=0
        logger.warning("Error in TRY on calcul_speed_coordinate")
    return current_speed
