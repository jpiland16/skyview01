from __future__ import annotations
import math
from datetime import datetime
from dataclasses import dataclass
from constants import SV_VIEW_RA_ROTATION

def positiveModulo(i, n):
    return (i % n + n) % n

def raDecToPosition(ra: float, dec: float):
    raRad = ra / 12 * math.pi - SV_VIEW_RA_ROTATION
    decRad = dec / 180 * math.pi
    vector = Vector(-math.cos(raRad), 0, math.sin(raRad)).scale(math.cos(decRad))
    vector.y = - math.sin(decRad)
    return vector

@dataclass
class Vector:
    x: float
    y: float
    z: float
    
    def getLength(self):
        return math.sqrt(self.x ** 2 + self.y ** 2 + self.z ** 2)

    def scale(self, r: float):
        """
        Returns a new Vector. Does not change this vector.
        """
        return Vector(self.x * r, self.y * r, self.z * r)
    
    def toQuaternion(self):
        return Quaternion(self.x, self.y, self.z, 0)
    
    def transformByQuaternion(self, q: Quaternion):
        return q.inverse().multiply(self.toQuaternion()).multiply(q).getVectorPart()

    def collapseToXY(self):
        return Vector(self.x, self.y, 0)
    
    def dotProduct(self, o: Vector):
        return self.x * o.x + self.y * o.y + self.z * o.z
    
    def crossProduct(self, o: Vector):
        return Vector(
            self.y * o.z - self.z * o.y,
            self.z * o.x - self.x * o.z,
            self.x * o.y - self.y * o.x,
        )
    
    def getCosineDistance(self, o: Vector):
        return self.dotProduct(o) / (self.getLength() * o.getLength())

    def getAngleTo(self, o: Vector):
        return math.acos(self.getCosineDistance(o))

@dataclass
class Quaternion:
    x: float
    y: float
    z: float
    w: float

    @classmethod
    def identity(cls):
        return Quaternion(0, 0, 0, 1)
    
    @classmethod
    def fromAxisAngle(cls, x, y, z, theta) :
        return Quaternion(
            x * math.sin(theta / 2),
            y * math.sin(theta / 2),
            z * math.sin(theta / 2),
            math.cos(theta / 2)
        )

    @classmethod
    def _multiply(cls, a: Quaternion, b: Quaternion):
        return Quaternion(
            (a.x * b.w) + (a.w * b.x) + (a.y * b.z) - (a.z * b.y),
            (a.y * b.w) + (a.w * b.y) + (a.z * b.x) - (a.x * b.z),
            (a.z * b.w) + (a.w * b.z) + (a.x * b.y) - (a.y * b.x),
            (a.w * b.w) - (a.x * b.x) - (a.y * b.y) - (a.z * b.z)
        )
    
    def getMagnitude(self):
        return math.sqrt(self.x ** 2 + self.y ** 2 + self.z ** 2 + self.w ** 2)
    
    def multiply(self, o: Quaternion):
        """
        Returns a new quaternion. Does not change either quaternion.
        """
        return Quaternion._multiply(self, o)
    
    def premultiply(self, o: Quaternion):
        return Quaternion._multiply(o, self)
    
    def inverse(self):
        return Quaternion(-self.x, -self.y, -self.z, self.w)
    
    def toAxisAngle(self):
        angle = 2 * math.acos(self.w)
        axis = Vector(self.x, self.y, self.z).scale(1 / math.sin(angle / 2))
        return axis, angle

    def getVectorPart(self):
        return Vector(self.x, self.y, self.z)

def get_julian_date():
        
    # NOTE: Taken from https://www.localsiderealtime.com/

    utc_now = datetime.utcnow()

    y = utc_now.year
    m = utc_now.month
    d = utc_now.day

    if m == 1 or m == 2:
        y = y - 1
        m = m + 12

    A = math.floor(y / 100)
    B = 2 - A + math.floor(A / 4)
    C = math.floor(365.25 * y)
    D = math.floor(30.6001 * (m + 1))
    
    return B + C + D + d + 1720994.5

def get_global_sidereal_time():

    # NOTE: Taken from https://www.localsiderealtime.com/

    utc_now = datetime.utcnow()

    julian_date = get_julian_date()
    hours = ((utc_now.second / 60) + utc_now.minute) / 60 + utc_now.hour

    S = julian_date - 2451545
    T = S / 36525
    T0 = 6.697374558 + (2400.051336 * T) + (0.000025862 * (T ** 2))

    if T0 < 0:
        T0 = T0 + 24 * abs(math.floor(T0/24))
    else:
        T0 = T0 - 24 * abs(math.floor(T0/24))

    T0 = T0 + hours * 1.002737909

    if T0 < 0:
        T0 += 24
    if T0 > 24:
        T0 -= 24

    return T0



def get_local_sidereal_time(longitude: float):

    # NOTE: Taken from https://www.localsiderealtime.com/

    global_sidereal_time = get_global_sidereal_time()
    local_sidereal_time = positiveModulo(global_sidereal_time + longitude / 15, 24)
    return local_sidereal_time

def get_local_sidereal_string(longitude: float):
    local_sidereal_time = get_local_sidereal_time(longitude)
    hour = math.floor(local_sidereal_time)
    minute = math.floor((local_sidereal_time - hour) * 60)
    second = math.floor((local_sidereal_time - hour - minute / 60) * 3600)
    return f"{hour:02d}:{minute:02d}:{second:02d}"

def print_local_sidereal_time(longitude: float):
    print(get_local_sidereal_string(longitude))

def get_current_quaternion(latitude: float, longitude: float):

    local_sidereal_time = get_local_sidereal_time(longitude)
    
    ra_rad = local_sidereal_time * 2 * math.pi / 24
    dec_rad = latitude * math.pi / 180

    ra_quaternion = Quaternion.fromAxisAngle(0, 1, 0, ra_rad)
    dec_quaternion = Quaternion.fromAxisAngle(1, 0, 0, -dec_rad)

    return ra_quaternion.multiply(dec_quaternion)

if __name__ == "__main__":
    print_local_sidereal_time(-78.82)
