"""
This libreary is the main function for main module

**It include:**

- loop_capture_data

- calcul_result

- write_result
"""

from logzero import logger
import time
import mathlib
from time import sleep
from pathlib import Path

import getpicture
import imagelib
import coordinatelib
import gyroscope
import magneto

# Description:Main program

#: folder for captured IMG (used only for simulation)
FOLDER_PICTURE ="img2"
# library initialisation
#: Create an instance of class picture_camera
CapturePicture=getpicture.picture_camera(FOLDER_PICTURE)
#: Create an instance of class gyroscope
GyroscopeISS=gyroscope.gyroscope()
#: Create an instance of class magnetic
MagneticISS=magneto.magnetic()
#: Create an instance of class caculate_img
CalculateImg=imagelib.caculate_img()

base_folder = Path(__file__).parent.resolve()

def loop_capture_data(EndTime,TIME):
    """
    :Description: Loop of (TIME) to capture Image data, GPS, Gyroscope and Magnetometer
    
    :param int EndTime: time to stop the loop
    :param int TIME: time between 2 points of data capture

    :Returns:
        - list_image ([struct_picture]):
          List of pictures captured
        
        - list_speed_image ([float]):
          List of speed of picture captured
        
        - list_coordinate_GPS ([struct_picture]):
          List of GPS coordinate of the picture captured
        
        - list_coordinate_gyroscope ([gyroscope_data]):
          List of gyroscope vector
          
        - list_coordinate_magnetic ([magnetic_data]):
          List of magnetic field vector

    """
    # initialisation of list
    #: list for speed calculation by picture
    list_speed_image=[]
    #: list for memory gyroscope axe
    list_coordinate_gyroscope=[]
    #: list for memory magnetic axe
    list_coordinate_magnetic=[]
    #: list for memory coordinate of each GPS position
    list_coordinate_GPS=[]
    #: list of all picture captured
    list_image=[]
    while time.time()<EndTime: 
        current_time=time.time()
        logger.info(f"Start a capture at:{current_time}")

        #correction for ISS elevation / position
        mathlib.iss_elevation, mathlib.iss_t_revolution, mathlib.circle_iss , mathlib.rayon_iss, mathlib.iss_speed_correction_earth_rotation= mathlib.calulate_ISS_correction(mathlib.iss)
        
        try:
            #get Gyroscope axe orientation
            gyro_tmp=gyroscope.gyroscope_data(GyroscopeISS.get_orientation(),time.time())
            if gyro_tmp.coord[0]!=0. :
                list_coordinate_gyroscope.append(gyro_tmp)
        except:
            logger.warning("Error in TRY on main on gyroscope")
        try:
            #get magnetic axe orientation
            magnetic_tmp=magneto.magnetic_data(MagneticISS.get_orientation(),time.time())
            if magnetic_tmp.coord[0]!=0. :
                list_coordinate_magnetic.append(magnetic_tmp)
        except:
            logger.warning("Error in TRY on main on magnetic")
        try:
            #take next picture
            picture=CapturePicture.get_next_picture()
            list_image.append(picture)
            
            #calculate speed by analyse (n-2;n-1) with n pictures
            if len(list_image)>2:
                speedIMG=CalculateImg.calculate_speed(list_image[len(list_image)-3],list_image[len(list_image)-1])
                if speedIMG>0:
                    list_speed_image.append(speedIMG)
                    logger.warning("Speed picture:" + str(speedIMG))
                speedIMG=CalculateImg.calculate_speed(list_image[len(list_image)-2],list_image[len(list_image)-1])
                if speedIMG>0:
                    list_speed_image.append(speedIMG)
                    logger.warning("Speed picture:" + str(speedIMG))
          
            #add coordinate of picture in the list
            list_coordinate_GPS.append(coordinatelib.coordinate_data(picture.latitude,picture.longitude,picture.time,mathlib.rayon_iss,mathlib.iss_speed_correction_earth_rotation))
        except:
            logger.warning("Error in TRY on main on  picture")

        while time.time()<(current_time+TIME): sleep(0.1) #wait until TME is not finish
            
    #end off data capture
    CapturePicture.end_cam()
    return list_image, list_speed_image, list_coordinate_GPS, list_coordinate_gyroscope, list_coordinate_magnetic


def calcul_result(list_speed_image, list_coordinate_GPS, list_coordinate_gyroscope, list_coordinate_magnetic,TIME):
    """
    :Description: Calculate the result of the previous loop
    
    :param [float] list_speed_image: List of speed of picture captured
    :param [struct_picture] list_coordinate_GPS: List of GPS coordinate of the picture captured
    :param [gyroscope_data] list_coordinate_gyroscope: List of gyroscope vector
    :param [magnetic_data] list_coordinate_magnetic: List of magnetic field vector
    :param float TIME: Time (s) between 2 points

    :Returns:
        - estimate_kmps (float): 
          estimate speed of ISS

        - speed_image (loat): 
          estimate speed of ISS with picture
          
        - speed_GPS (loat):
          estimate speed of ISS with GPS
          
        - speed_gyroscope (float):
          estimate speed of ISS with gyroscope
          
        - speed_magnetic (float): 
          estimate speed of ISS with magnetic field

    """
    list_speed_coordinate_GPS=[]
    #calculate speed with GPS coordinate
    for i in range(len(list_coordinate_GPS)):
        if i>4: #calculate speed by analyse (n-4;n-3;n-2;n-1)    
            speed=coordinatelib.calcul_speed_coordinate(list_coordinate_GPS[i-4],list_coordinate_GPS[i])
            list_speed_coordinate_GPS.append(speed)
            speed=coordinatelib.calcul_speed_coordinate(list_coordinate_GPS[i-3],list_coordinate_GPS[i])
            list_speed_coordinate_GPS.append(speed)
            speed=coordinatelib.calcul_speed_coordinate(list_coordinate_GPS[i-2],list_coordinate_GPS[i])
            list_speed_coordinate_GPS.append(speed)
            speed=coordinatelib.calcul_speed_coordinate(list_coordinate_GPS[i-1],list_coordinate_GPS[i])
            list_speed_coordinate_GPS.append(speed)
            
    #calculate speed with gyroscope axe
    speed_gyroscope=GyroscopeISS.calcul_speed_gyroscope(list_coordinate_gyroscope,TIME)

    #calculate speed with gyroscope axe
    speed_magnetic=MagneticISS.calcul_speed_magneto(list_coordinate_magnetic,TIME)

    #create file with brut result
    f = open(base_folder /'resultDetail.txt', 'wt',encoding="utf-8")
    f.write("\n")    
    f.write("*******************************************\n")
    f.write("              With Out Filter\n")
    f.write("*******************************************\n")
    f.write("\n")
    t="Speed mean:{:.4f} Km/s\n".format((mathlib.mean(list_speed_image)+mathlib.mean(list_speed_coordinate_GPS)+speed_gyroscope+speed_magnetic)/4.)
    f.write(t)
    f.write("\n")
    t="Speed Img:{:.4f} Km/s\n".format(mathlib.mean(list_speed_image))
    f.write(t)
    t="Speed GPS:{:.4f} Km/s\n".format(mathlib.mean(list_speed_coordinate_GPS))
    f.write(t)
    t="Speed Gyroscope:{:.4f} Km/s\n".format(speed_gyroscope)
    f.write(t)
    t="Speed magnetic:{:.4f} Km/s\n".format(speed_magnetic)
    f.write(t)
    f.write("\n")    
    f.write("*******************************************\n")
    f.write("\n")
    f.close()

    #remove value out of range(mean) for GPS and Img and to correct gyroscope; magnetic
    for i in range(4): #4 loops for remove the max error
        temp_estimate_kmps=[]
        mean_speed_image=mathlib.mean(list_speed_image)
        mean_speed_coordinate_GPS=mathlib.mean(list_speed_coordinate_GPS)
        
        if mean_speed_image>(4+i/2) and mean_speed_image<(10-i/2): temp_estimate_kmps.append(mean_speed_image)
        if mean_speed_coordinate_GPS>(4+i/2) and mean_speed_coordinate_GPS<(10-i/2): temp_estimate_kmps.append(mean_speed_coordinate_GPS)
        if speed_gyroscope>(4+i/2) and speed_gyroscope<(10-i/2): temp_estimate_kmps.append(speed_gyroscope)
        if speed_magnetic>(4+i/2) and speed_magnetic<(10-i/2): temp_estimate_kmps.append(speed_magnetic)   
        mean_speed=mathlib.mean(temp_estimate_kmps)
        std_dev_speed=mathlib.standard_deviation(temp_estimate_kmps)
        logger.info(f"with outfilter mean_speed:{mean_speed} std_dev_speed:{std_dev_speed}")
        logger.info(f"with outfilter mean_speed img:{mean_speed_image} std_dev_speed:{mathlib.standard_deviation(list_speed_image)}")
        logger.info(f"with outfilter mean_speed GPS:{mean_speed_coordinate_GPS} std_dev_speed:{mathlib.standard_deviation(list_speed_coordinate_GPS)}")
        
        #remove bad computation in picture
        list_speed_image=mathlib.delete_error(list_speed_image,mean_speed,std_dev_speed)
        #remove bad computation in GPS coordinate
        list_speed_coordinate_GPS=mathlib.delete_error(list_speed_coordinate_GPS,mean_speed,std_dev_speed)
        #correct speed_gyroscope and speed_magnetic by 1/4 delta
        speed_gyroscope=speed_gyroscope - ((speed_gyroscope-mean_speed)/4)
        speed_magnetic=speed_magnetic - ((speed_magnetic-mean_speed)/4)
        
    #calculate medium velocity with remove value out of range
    temp_estimate_kmps=[]
    mean_speed_image=mathlib.mean(list_speed_image)
    mean_speed_coordinate_GPS=mathlib.mean(list_speed_coordinate_GPS)
    if mean_speed_image>4 and mean_speed_image<10: temp_estimate_kmps.append(mean_speed_image)
    if mean_speed_coordinate_GPS>4 and mean_speed_coordinate_GPS<10: temp_estimate_kmps.append(mean_speed_coordinate_GPS)
    if speed_gyroscope>4 and speed_gyroscope<10: temp_estimate_kmps.append(speed_gyroscope)
    if speed_magnetic>4 and speed_magnetic<10: temp_estimate_kmps.append(speed_magnetic)
    estimate_kmps=mathlib.mean(temp_estimate_kmps)
    return estimate_kmps,mean_speed_image, mean_speed_coordinate_GPS,speed_gyroscope,speed_magnetic

def write_result(estimate_kmps,speed_image, speed_GPS,speed_gyroscope,speed_magnetic):
    """
    :Description: Write the result in file and in loogbook

    :param float estimate_kmps: estimate speed of ISS
    :param float speed_image: estimate speed of ISS with picture
    :param float speed_GPS: estimate speed of ISS with GPS
    :param float speed_gyroscope: estimate speed of ISS with gyroscope
    :param float speed_magnetic: estimate speed of ISS with magnetic field
    
    """    
    
    # Format the estimate_kmps to have a precision
    # of 5 significant figures
    estimate_kmps_formatted = "{:.4f}".format(estimate_kmps)

    # Create a string to write to the file
    output_string = estimate_kmps_formatted
    f = open(base_folder /'result.txt', 'wt',encoding="utf-8")
    f.write(output_string)
    f.close()
    logger.warning(f"Result:{output_string}")

    #log all results
    logger.info("")    
    logger.info("*******************************************")
    logger.info("")
    logger.info(f"Speed mean:{estimate_kmps} Km/s")
    logger.info("")
    logger.info(f"iss_elevation={mathlib.iss_elevation}")
    logger.info(f"circle_iss={mathlib.circle_iss}")
    logger.info(f"rayon_iss={mathlib.rayon_iss}")
    logger.info(f"iss_speed_correction_earth_rotation={mathlib.iss_speed_correction_earth_rotation}")
    logger.info("")
    logger.info(f"Speed Img: {speed_image} Km/s")
    logger.info(f"Speed GPS: {speed_GPS} Km/s")
    logger.info(f"Speed Gyroscope: {speed_gyroscope} Km/s")
    logger.info(f"Speed magnetic: {speed_magnetic} Km/s")
    
    #create file with brut result
    f = open(base_folder /'resultDetail.txt', 'at',encoding="utf-8")
    f.write(output_string)
    f.write("\n")    
    f.write("*******************************************\n")
    f.write("\n")
    t="Speed mean:{:.4f} Km/s \n".format(estimate_kmps)
    f.write(t)    
    f.write("\n")
    t="Speed Img:{:.4f} Km/s\n".format(speed_image)
    f.write(t)
    t="Speed GPS:{:.4f} Km/s\n".format(speed_GPS)
    f.write(t)
    t="Speed Gyroscope:{:.4f} Km/s\n".format(speed_gyroscope)
    f.write(t)
    t="Speed magnetic:{:.4f} Km/s\n".format(speed_magnetic)
    f.write(t)     
    f.write("\n")
    t="iss_elevation:{:.4f} m\n".format(mathlib.iss_elevation)
    f.write(t)    
    t="circle_iss:{:.4f} m\n".format(mathlib.circle_iss)
    f.write(t)    
    t="rayon_iss:{:.4f} m\n".format(mathlib.rayon_iss)
    f.write(t)    
    t="iss_t_revolution:{:.4f} s\n".format(mathlib.iss_t_revolution)
    f.write(t) 
    t="theorical speed:{:.4f} Km/s\n".format((mathlib.circle_iss/mathlib.iss_t_revolution)/1000.)
    f.write(t)
    t="iss_speed_correction_earth_rotation:{:.4f} Km/s\n".format(mathlib.iss_speed_correction_earth_rotation)
    f.write(t)    
   
    f.close()
