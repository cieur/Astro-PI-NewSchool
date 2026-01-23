"""

This library capture and analyse magnetic orientation to calculate the speed of ISS

It include:

class magnetic_data
    it is a structure to save data:
        - coord: It is the x,y,z value of magnetic field
    
        - coord_time: Time when the data was captured.
    
    
class magnetic
    This library capture and analyse magnetic orientation to calculate the speed of ISS
    it read value on sense_hat captor and write value on "FILE_MAGNETO" or rad value from the file for debug (without sense hat):
    
    - get_orientation: to capture the magnetic axe
    
    - calcul_speed_magneto: to calculate the speed of points captured on a sphere
    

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

base_folder = Path(__file__).parent.resolve()
#: number of continuous data reading to reduce mean error on a capture
NB_GET_MAGNETOMETRE=1
#: name of the file for read/write magnetometre data
FILE_MAGNETO=base_folder /"magneto.txt" 

class magnetic_data:
    """
    It is a structure to save data:
        - coord: It is the x,y,z vector value of magnetic field
        
        - coord_time: Time when the data was captured.

    """
    coord=[0.,0.,0.]
    coord_time:float
    
    # inistalisation of an element
    def __init__(self, coord,coord_time):
        self.coord=coord
        self.coord_time=coord_time

class magnetic:
    """
    It is class to manipulate magnetic field.
        the magnetic field is read from sensHAT captor or reading on file (for simulation).
    """

    # initialisation of the class
    #: object class sense_hat. Null if sensHAT not found in this case use local file data
    sense=None
    #: file for save/read date from Magnetometer
    file_magnetic=None 
    try: #: try to use sense_hat
        from sense_hat import SenseHat
        sense = SenseHat()
        logger.warning("With Magnetometre")
    except ImportError: 
        #: initialisation withOut Magnetometre
        sense=None
        file_magnetic = open(FILE_MAGNETO, 'rt',encoding="utf-8")
        logger.warning("WithOut Magnetometre")
    except:
        logger.error("Impossible to declare Magnetometre")
        
    def get_orientation(self):
        """
        :Description: Get the orientation by magnetic field on SensHAT
        
        :param: None

        :Returns: coord(x,y,z): value x,y,z of magnetic field

        """
        try:
            logger.info("get_orientation()")
            if self.sense:
                #using sens hat
                x=0
                y=0
                z=0
                for i in range(NB_GET_MAGNETOMETRE): #5 capture for remove incertitude
                    orientation = self.sense.get_compass_raw()
                    x+=orientation["x"]
                    y+=orientation["y"]
                    z+=orientation["z"]
                vals="x: {}, y: {}, z: {}\n".format(x/NB_GET_MAGNETOMETRE,y/NB_GET_MAGNETOMETRE,z/NB_GET_MAGNETOMETRE)
                self.file_magnetic = open(FILE_MAGNETO, 'at',encoding="utf-8")
                self.file_magnetic.write(str(vals))
                self.file_magnetic.close()
                line=vals
            else:
                #using file for simulation
                line = self.file_magnetic.readline()
                if not line:
                    logger.info("Exit get_orientation ==> [0,0,0]")
                    return [0.,0.,0.]
            logger.info(f"line magneto={line}")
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


    def calcul_speed_magneto(self,list_coordinate_magneto,TIME):
        """
        :Description: calculate the speed of ISS by try to found a sinus regression of the list of points.
        
        :param [magnetic_data] list_coordinate_magneto: list of point x,y,z and time of magnetic field captured
        :param float TIME: Time (s) between 2 points

        :Returns: speed(float): Speed of ISS
            
        """
        try:
            logger.info("calcul_speed_magneto()")
            frequencex, frequencey, frequencez=mathlib.RegressionSinus(list_coordinate_magneto,TIME)
            
            #calculate speed of each axes
            speed_axe_x=mathlib.circle_iss*frequencex/1000
            logger.info(f"Speed Magneto axe x: {speed_axe_x}")
            speed_axe_y=mathlib.circle_iss*frequencey/1000
            logger.info(f"Speed Magneto axe y: {speed_axe_y}")
            speed_axe_z=mathlib.circle_iss*frequencez/1000
            logger.info(f"Speed Magneto axe z: {speed_axe_z}")
            
            #remove value out of range
            tempSpeed=[]
            if speed_axe_x>4 and speed_axe_x<10: tempSpeed.append(speed_axe_x)
            if speed_axe_y>4 and speed_axe_y<10: tempSpeed.append(speed_axe_y)
            if speed_axe_z>4 and speed_axe_z<10: tempSpeed.append(speed_axe_z)
            speed=mathlib.mean(tempSpeed)
        except:
            speed=0
            logger.warning("Error in TRY on calcul_speed_magneto")
        logger.info(f"Exit calcul_speed_magneto ==> {speed}")
        return speed


        
