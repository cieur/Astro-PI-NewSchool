"""
This library capture and analyse gyroscope orientation to calculate the speed of ISS

It include:

class gyroscope_data
    it is a structure to save data:
        - coord: it is the x,y,z value of magnetic field
    
        - coord_time: it is the time to the data capture
    
    
class gyroscope
    This library capture and analyse gyroscope orientation to calculate the speed of ISS
    it read value on sense_hat captor and write value on "FILE_GYROSCOPE" or read value from the file for debug (without sense hat):  
    
    - get_orientation: to capture the gyroscope axe
    
    - calcul_speed_gyroscope: to calculate the speed on list of vector captured on a sphere
    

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


from pathlib import Path
from logzero import logger
import mathlib

#: number of continuous data reading to reduce mean error on a capture
NB_GET_GYROSCOPE=1

base_folder = Path(__file__).parent.resolve()
#: name of the file for read/write gyroscope data
FILE_GYROSCOPE=base_folder / "gyroscope.txt" 

class gyroscope_data:
    """
    It is a structure to save data:
        - coord: It is the x,y,z value of gyroscope vector
        
        - coord_time: Time when the data was captured.

    """
    coord=[0.,0.,0.]
    coord_time:float
    
    # inistalisation of an element
    def __init__(self, coord,coord_time):
        logger.info(f"gyroscope_data({coord},{coord_time}")
        self.coord=coord
        self.coord_time=coord_time

class gyroscope:
    """
    It is class to manipulate gyroscope vector.
        the gyroscope vector are read from senshat captor or reading on file (for simulation).
    """

    # initialisation of the class
    #: object class sense_hat. Null if sensHAT not found in this case use local file data
    sense=None
    #: file for save/read date from gyroscope    
    file_gyroscope=None 
    try: # try to use sense_hat
        from sense_hat import SenseHat
        sense = SenseHat()
        logger.warning("With Gyroscope")
    except ImportError: 
        #initialisation withOut Gyroscope
        sense=None
        file_gyroscope = open(FILE_GYROSCOPE, 'rt',encoding="utf-8")
        logger.warning("WithOut Gyroscope")
    except:
        logger.error("Impossible to declare gyroscope")
        
    def get_orientation(self):
        """

        :Description: Get the orientation to gyroscope on SensHAT
        
        :param: None

        :Returns: coord(x,y,z): value x,y,z of gyroscope vector

        """
        try:
            logger.info("get_orientation()")
            if self.sense:
                #using sens hat
                pitch=0
                roll=0
                yaw=0
                for i in range(NB_GET_GYROSCOPE): #5 capture for remove incertitude
                    orientation_rad = self.sense.get_orientation_radians()
                    pitch+=orientation_rad["pitch"]
                    roll+=orientation_rad["roll"]
                    yaw+=orientation_rad["yaw"]
                #vals="p: {pitch}, r: {roll}, y: {yaw}\n".format(**orientation_rad)
                vals="p: {}, r: {}, y: {}\n".format(pitch/NB_GET_GYROSCOPE,roll/NB_GET_GYROSCOPE,yaw/NB_GET_GYROSCOPE)
                self.file_gyroscope = open(FILE_GYROSCOPE, 'at',encoding="utf-8")
                self.file_gyroscope.write(str(vals))
                self.file_gyroscope.close()
                line=vals
            else:
                #using file for simulation
                line = self.file_gyroscope.readline()
                if not line:
                    logger.info("Exit get_orientation ==> [0,0,0]")
                    return [0.,0.,0.]
            logger.info(f"line={line}")
            split_line=line.split(",")
            coord=[0.,0.,0.]
            coord[0]=float(split_line[0].split(" ")[1])
            coord[1]=float(split_line[1].split(" ")[2])
            coord[2]=float(split_line[2].split(" ")[2])
            logger.info(f"Exit get_orientation ==> {coord}")
        except:
            coord=[0.,0.,0.]
            logger.warning("Error in TRY on get_orientation")
        return coord

    def calcul_speed_gyroscope(self,list_coordinate_gyroscope,TIME):
        """
        :Description: calculate the speed of ISS by try to found a sinus regression of the list of vector.
        
        :param [gyroscope_data] list_coordinate_gyroscope: list of point x,y,z and time of gyroscope vector captured
        :param float TIME: Time (s) between 2 points

        :Returns: speed(float): Speed of ISS
            
        """        
        try:
            logger.info("calcul_speed_gyroscope()")
            frequencex, frequencey, frequencez=mathlib.RegressionSinus(list_coordinate_gyroscope,TIME)
            
            #calculate speed of each axes
            speed_axe_x=mathlib.circle_iss*frequencex/1000
            logger.info(f"Speed Gyro axe x: {speed_axe_x}")
            speed_axe_y=mathlib.circle_iss*frequencey/1000
            logger.info(f"Speed Gyro axe y: {speed_axe_y}")
            speed_axe_z=mathlib.circle_iss*frequencez/1000
            logger.info(f"Speed Gyro axe z: {speed_axe_z}")
            
            #remove value out of range
            tempSpeed=[]
            if speed_axe_x>4 and speed_axe_x<10: tempSpeed.append(speed_axe_x)
            if speed_axe_y>4 and speed_axe_y<10: tempSpeed.append(speed_axe_y)
            if speed_axe_z>4 and speed_axe_z<10: tempSpeed.append(speed_axe_z)
            speed=mathlib.mean(tempSpeed)
        except:
            speed=0
            logger.warning("Error in TRY on calcul_speed_gyroscope")
        logger.info(f"Exit calcul_speed_gyroscope ==> {speed}")
        return speed
            

        
