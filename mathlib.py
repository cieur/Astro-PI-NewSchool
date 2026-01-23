# -*- coding: utf-8 -*-
__author__ = "NANCY, ARTHUR, MATHIS, MATTHEW"
__copyright__ = "Copyright 2025/2026, NewSchool College"
__credits__ = ["NANCY", "ARTHUR", "MATHIS", "MATTHEW"]
__license__ = "GPL"
__version__ = "1.0.1"
__maintainer__ = "NewSchool College"
__email__ = "astropi.newschool2025@free.fr"
__status__ = "Development" #"Production"
__module__ = "mathlib"
"""

library mathematical to calculate
    mean: meam of a list
    standard_deviation: standard deviation of a list
    delete_error: remove element in list outside of deviation (écart type)
    RegressionSinus(list_coordinate): Function to determine the frequency of 3 axes by found a sinus from points

"""
from logzero import logger
import math
from math import sin, cos, pi, atan2, sqrt
import numpy as np
from scipy.optimize import curve_fit

#: ISS class
iss=None

#: ISS elevation (m)
iss_elevation=430_000.

#: Time to ISS revolution (s)
iss_t_revolution=90.

#: ISS circle (m)
circle_iss=0.

#: rayon center heart to ISS (m)
rayon_iss=0.
mean_rayon_iss=0.
nb_pt_rayon_iss=0.

#: Earth size (m)
R_EARTH = 6_378_137. 

#: Gravity Universal Constant
UNIVERSAL_GRAVITY=6.67408e-11

#: Earth masse (g)
M_EARTH=5.9722e+24

#:Earth speed 1 670 km/h ==> 0,4638 km/s
M_EARTH_SPEED=0.4638

#:Angulaire Earth speed  rad/s
M_EARTH_ANGULAIRE_SPEED=6.5322935016076702145897476455804e-13

#:ISS speed correction due to earth rotation km/s
iss_speed_correction_earth_rotation=0,49516326




def __init__():
    """
    
    Description: internal function to initialise iss objet
    
    :returns: iss objet
   
    """
    try:
        #initialisation with ISS elevation
        from astro_pi_orbit import ISS
        iss = ISS()
        logger.warning("With elevation ISS correction for MathLib")
    except ImportError:
        iss=None
        logger.warning("WithOut elevation ISS correction for MathLib")
    except:
        logger.error("Impossible to elevation ISS correction for MathLib")
    return iss

def calulate_ISS_correction(iss):
    """
    
    Description: function to calculate correction to ISS elevation
    
    The function determines the altitude of the ISS, the revolution time, the size of the orbit and 
    the correction to be made with respect to the Earth's rotation as a function of the latitude of the ISS.
        
    :returns: iss_elevation, iss_t_revolution, circle_iss, rayon_iss and iss_speed_correction_earth_rotation
   
    """    
    global mean_rayon_iss
    global nb_pt_rayon_iss
    if iss!=None:
        point= iss.coordinates() #ISS coordinates
        logger.info(f"iss.coodinates={point}")
        iss_elevation = point.elevation.km * 1000 #ISS elevation
    else:
        iss_elevation=430_000.
        logger.warning("WithOut elevation ISS correction for MathLib")
    rayon_iss=iss_elevation + R_EARTH
    mean_rayon_iss+=rayon_iss
    nb_pt_rayon_iss+=1
    
    localmean_rayon_iss=mean_rayon_iss/nb_pt_rayon_iss
    circle_iss = localmean_rayon_iss * 2 * math.pi #km #default circle for ISS
    iss_t_revolution=2*np.pi*math.sqrt(localmean_rayon_iss*localmean_rayon_iss*localmean_rayon_iss/(M_EARTH*UNIVERSAL_GRAVITY))
    iss_speed_correction_earth_rotation=M_EARTH_SPEED * (rayon_iss/R_EARTH)*cos(point.latitude.degrees / (180.0*pi))

    logger.info(f"iss.elevation={iss_elevation}")
    logger.info(f"iss_t_revolution={iss_t_revolution}")
    logger.info(f"circle_iss={circle_iss}")
    logger.info(f"rayon_iss={rayon_iss}")
    logger.info(f"iss_speed_correction_earth_rotation={iss_speed_correction_earth_rotation}")
    return iss_elevation, iss_t_revolution, circle_iss, rayon_iss,iss_speed_correction_earth_rotation

iss=__init__()
iss_elevation, iss_t_revolution, circle_iss , rayon_iss, iss_speed_correction_earth_rotation= calulate_ISS_correction(iss)

def mean(numbers):
    """
    
    Description: Calculate the mean of a list
    
    :param [float] numbers: List of number to be mean
    
    :returns: Mean of the list
   
    """
    try:
        if len(numbers)==0: # check cas of list is empty
            return 0
        return sum(numbers)/len(numbers)
    except:
        logger.info("try in mean()")        
        return 0



def standard_deviation(numbers):
    """
    
    Description: Calculate the standard deviation (écart type) of a list

    :param [float] numbers: List to calculate the standard deviation

    :returns: Standard deviation of the list
    
    """
    try:
        if len(numbers)==0: # check cas of list is empty
            return 0
        means = mean(numbers)
        var = sum((l - means) ** 2 for l in numbers) / len(numbers)
        return math.sqrt(var)
    except:
        logger.info("try in standard_deviation()")
        return 0

def delete_error(list_speed,mean_local,std_dev):
    """
    
    Description: Remove element in list outside of deviation (écart type)

    :param [float] list_speed: List to be clean
    :param float mean: Mean of the list
    :param float std_dev: Standard deviation of the list

    :returns: list cleaned
    
    """
    try:
        tmp_list_speed=[]
        for speedTMP in list_speed:
            if mean_local-std_dev<speedTMP and speedTMP>4 and speedTMP<mean_local+std_dev and speedTMP<10: # for remove big error outside standard deviation and 4<value<10
                tmp_list_speed.append(speedTMP)
        if len(tmp_list_speed)==0: tmp_list_speed=list_speed # can not be empty
        return tmp_list_speed
    except:
        logger.info("try in delete_error()")
        return list_speed

def sinusoid(x0,A,omega,phase,offset):
    """
    
    Description: Function to found sinusoid from a list of points. This function is call by RegessionSinus

    :param x0: angle
    :param A: amplitude
    :param omega: frequency
    :param phase: phase of the sin
    :param offset: offset of the sin 

    :returns: sinus calculated
    
    """
    return A*np.sin(omega*x0+phase) + offset


def RegressionSinus(list_coordinate,TIME):
    """
    
    Description: Function to determine the frequency of 3 axes by found a sinus from points

    :param [coordinate_data] list_coordinate: List of point with the structure
        coord=[angle axe x,angle axe y,angle axe z]
        coord_time:int
    :param float TIME: Time (s) between 2 points

    :returns: Freqency of x, y z
    
    """
    try:
        logger.info(f"RegressionSinus()")
        delta_time=0
        nb_pt=0
        for i in range(len(list_coordinate)-2):
            if list_coordinate[i+1].coord_time-list_coordinate[i].coord_time + 1 > TIME and list_coordinate[i+1].coord_time-list_coordinate[i].coord_time - 1 < TIME:
                delta_time=delta_time+list_coordinate[i+1].coord_time-list_coordinate[i].coord_time
                nb_pt=nb_pt+1
                #logger.info(f"Time {i} {list_coordinate[i+1].coord_time} {list_coordinate[i].coord_time} {list_coordinate[i+1].coord_time-list_coordinate[i].coord_time} {nb_pt}")
            
        #logger.info(f"delta time before: {delta_time} {nb_pt}")
        delta_time=delta_time/nb_pt
        logger.info(f"delta time: {delta_time}")
    
        t0=list_coordinate[0].coord_time
        x = np.array([p.coord_time-t0 for p in list_coordinate])
        yx = np.array([p.coord[0] for p in list_coordinate])
        yy = np.array([p.coord[1] for p in list_coordinate])
        yz = np.array([p.coord[2] for p in list_coordinate])

        popt, pcov = curve_fit(sinusoid, x, yx, p0=[1.,iss_t_revolution/(np.pi*90),0,1.34])
        frequencyx=1/(180*np.pi*delta_time*popt[1])*10

        popt, pcov = curve_fit(sinusoid, x, yy, p0=[1.,iss_t_revolution/(np.pi*90),0,1.34])
        frequencyy=1/(180*np.pi*delta_time*popt[1])*10

        popt, pcov = curve_fit(sinusoid, x, yz, p0=[1.,iss_t_revolution/(np.pi*90),0,1.34])
        frequencyz=1/(180*np.pi*delta_time*popt[1])*10
    
        logger.info(f"exit RegressionSinus ==> {frequencyx},{frequencyy},{frequencyz}")
        return frequencyx, frequencyy, frequencyz
    except:
        logger.info("TRY in RegressionSinus()")
        return 0.,0.,0.


