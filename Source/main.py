# -*- coding: utf-8 -*-
__author__ = "NANCY, ARTHUR, MATHIS, MATTHEW"
__copyright__ = "Copyright 2025/2026, NewSchool College"
__credits__ = ["NANCY", "ARTHUR", "MATHIS", "MATTHEW"]
__license__ = "GPL"
__version__ = "1.0.1"
__maintainer__ = "NewSchool College"
__email__ = "astropi.newschool2025@free.fr"
__status__ = "Development" #"Production"


###################################################
#                                                 #
# many thank to the team BIOTESC for this project  #
#                                                 #
###################################################


import logzero
from logzero import logger
import time
import mainFct

# initalisation for the logger
logzero.logfile("main.log")
logger.info(f"Started at {time.asctime()}")

#: Time (s) between 2 points
TIME = 5
#: Time (s) to execute the program (max 9.5*60 s==> 9,30 minutes)
TIMETOTAL= 60*9.5

#: Estimate speed of ISS in Km/s
estimate_kmps=0.
#: start time of the programm
StartTime=time.time()

#Capture data
list_image, list_speed_image, list_coordinate_GPS, list_coordinate_gyroscope, list_coordinate_magnetic= mainFct.loop_capture_data(StartTime + TIMETOTAL,TIME)
#Calculate the result
estimate_kmps,speed_image, speed_GPS,speed_gyroscope,speed_magnetic=mainFct.calcul_result(list_speed_image, list_coordinate_GPS, list_coordinate_gyroscope, list_coordinate_magnetic,TIME)
#Write the result
mainFct.write_result(estimate_kmps,speed_image, speed_GPS,speed_gyroscope,speed_magnetic)


logger.info(f"Finish at {time.asctime()}, {time.time()- StartTime} s")    

