import math
import drawsvg as draw
from dataclasses import dataclass
from geometry import Vector, Quaternion, positiveModulo, raDecToPosition
from constants import SV_DRAW_SIZE, SV_GREAT_CIRCLE_BORDER, SV_STROKE_WIDTH

@dataclass
class SkyViewState:
    quaternion: Quaternion
    ctx: draw.Drawing
    sizeBorderless: int = (SV_DRAW_SIZE // 2) - SV_GREAT_CIRCLE_BORDER - 5
    centerX: int = SV_DRAW_SIZE // 2
    centerY: int = SV_DRAW_SIZE // 2
    solidColor: str = "#ddeeff"
    opacity: float = 0.25

    def draw_ellipse(self, centerX: float, centerY: float, radiusX: float, radiusY: float, angle: float, startAngle: float, stopAngle: float, stroke=None, stroke_width=None, stroke_opacity=None):

        if stroke is None:
            stroke = self.solidColor
        if stroke_opacity is None:
            stroke_opacity = self.opacity
        if stroke_width is None:
            stroke_width = SV_STROKE_WIDTH

        if (stopAngle - startAngle) == 2 * math.pi:
            self.ctx.append(draw.Ellipse(
                0, 0, radiusX, radiusY, transform=f"translate({centerX},{centerY}) rotate({angle * 180 / math.pi}) ", stroke_width=stroke_width, fill_opacity=0, stroke=stroke, stroke_opacity=stroke_opacity
            ))
            return

        start_location_untransformed = Vector(
            radiusX * math.cos(startAngle),
            radiusY * math.sin(startAngle), # y-dir is flipped
            0
        )
        stop_location_untransformed = Vector(
            radiusX * math.cos(stopAngle),
            radiusY * math.sin(stopAngle), # y-dir is flipped
            0
        )

        rotation = Quaternion.fromAxisAngle(0, 0, 1, -angle)

        start_location = start_location_untransformed.transformByQuaternion(rotation)
        start_location.x += centerX
        start_location.y += centerY

        stop_location = stop_location_untransformed.transformByQuaternion(rotation)
        stop_location.x += centerX
        stop_location.y += centerY

        clockwise = 1
        large_arc = int(stopAngle - startAngle > math.pi)

        # print(centerX)
        # print(centerY)
        # print(start_location)
        # print(stop_location)

        ellipse = draw.Path(fill=None, fill_opacity=0, stroke=stroke, stroke_width=stroke_width, stroke_opacity=stroke_opacity)
        ellipse.M(start_location.x, start_location.y)
        ellipse.A(radiusX, radiusY, angle * 180 / math.pi, large_arc, clockwise, stop_location.x, stop_location.y)
        # ellipse.Z()

        self.ctx.append(ellipse)

class SkyObject:
    def draw(self, svs: SkyViewState):
        pass


@dataclass
class Star(SkyObject):
    ra: float
    dec: float
    magnitude: float
    name: str

    def __post_init__(self):
        self.position = raDecToPosition(self.ra, self.dec)

    def draw(self, svs: SkyViewState):
        transformedPosition = self.position.transformByQuaternion(svs.quaternion).scale(svs.sizeBorderless)

        if transformedPosition.z > 0:
            return
        
        brightness = 7 * (1.4 ** -self.magnitude)

        if transformedPosition.collapseToXY().getLength() + brightness > svs.sizeBorderless:
            return
        
        opacity = min(brightness / 3 * svs.opacity, 1)

        svs.ctx.append(
            draw.Circle(svs.centerX + transformedPosition.x, svs.centerY + transformedPosition.y, brightness, fill=svs.solidColor, fill_opacity=opacity)
        )



@dataclass
class SkyGreatCircleSegment(SkyObject):
    ra1: float
    dec1: float
    ra2: float
    dec2: float

    def __post_init__(self):
        self.position1 = raDecToPosition(self.ra1, self.dec1)
        self.position2 = raDecToPosition(self.ra2, self.dec2)
        normalTemp = self.position1.crossProduct(self.position2)
        self.normal = normalTemp.scale(1 / normalTemp.getLength())

    def draw(self, svs: SkyViewState):
        
        pos1transformed = self.position1.transformByQuaternion(svs.quaternion)
        pos2transformed = self.position2.transformByQuaternion(svs.quaternion)

        if pos1transformed.z > 0 and pos2transformed.z > 0:
            return
        
        normalTransformed = self.normal.transformByQuaternion(svs.quaternion).scale(svs.sizeBorderless)

        cosineDistance = normalTransformed.getCosineDistance(Vector(0, 0, 1))

        majorAxisLength = svs.sizeBorderless
        minorAxisLength = abs(cosineDistance) * svs.sizeBorderless

        normalCollapsed = normalTransformed.collapseToXY()

        negator = -1 if normalCollapsed.y > 0 else 1

        theta = positiveModulo(
            0 if normalCollapsed.getLength() == 0 else normalCollapsed.getAngleTo(Vector(-1, 0, 0)) * negator,
            math.pi
        )

        circleOneFourthVec = Vector(-math.cos(math.pi/2 - theta), math.sin(math.pi / 2 - theta), 0)

        def getDistanceToOneFourthVec(vec: Vector):
            angle = vec.getAngleTo(circleOneFourthVec)
            if (vec.z > 0):
                angle = 2 * math.pi - angle
            return angle
        
        startAngle = getDistanceToOneFourthVec(pos1transformed)
        stopAngle = getDistanceToOneFourthVec(pos2transformed)

        cropTo = 0 if abs(startAngle - stopAngle) > math.pi else math.pi

        if startAngle > math.pi:
            startAngle = cropTo
        if stopAngle > math.pi:
            stopAngle = cropTo

        startAngle += math.pi / 2
        stopAngle += math.pi / 2

        if (not ((normalTransformed.z * normalTransformed.x > 0 and theta >= math.pi / 2) or (normalTransformed.z * normalTransformed.x < 0 and theta < math.pi / 2))):
            startAngle = math.pi - startAngle
            stopAngle  = math.pi - stopAngle

        if positiveModulo(stopAngle - startAngle, 2 * math.pi) > math.pi:
            startAngle, stopAngle = stopAngle, startAngle

        # print(self.ra1, self.dec1, self.ra2, self.dec2)

        svs.draw_ellipse(
            centerX = svs.centerX,
            centerY = svs.centerY,
            radiusX = minorAxisLength,
            radiusY = majorAxisLength,
            angle = theta,
            startAngle = startAngle,
            stopAngle = stopAngle,
            stroke_opacity=0.1
        )


@dataclass
class SkyLineElement(SkyObject):
    ra1: float
    dec1: float
    ra2: float
    dec2: float
    c1: str
    c2: str

    def __post_init__(self):
        self.position1 = raDecToPosition(self.ra1, self.dec1)
        self.position2 = raDecToPosition(self.ra2, self.dec2)

    def draw(self, svs: SkyViewState):
        
        pos1transformed = self.position1.transformByQuaternion(svs.quaternion)
        pos2transformed = self.position2.transformByQuaternion(svs.quaternion)

        if pos1transformed.z > 0 and pos2transformed.z > 0:
            return
        
        if pos1transformed.z > 0 or pos2transformed.z > 0:

            if pos1transformed.z > 0:
                belowPlane = pos2transformed
                abovePlane = pos1transformed
            else:
                belowPlane = pos1transformed
                abovePlane = pos2transformed

            deltaX = abovePlane.x - belowPlane.x
            deltaY = abovePlane.y - belowPlane.y
            deltaZ = abovePlane.z - belowPlane.z

            dXdZ = deltaX / deltaZ
            dYdZ = deltaY / deltaZ
            zDist = -belowPlane.z

            startPoint = belowPlane.scale(svs.sizeBorderless)
            stopPoint = Vector(belowPlane.x + dXdZ * zDist, belowPlane.y + dYdZ * zDist, 0).scale(svs.sizeBorderless)

        else:
            startPoint = pos1transformed.scale(svs.sizeBorderless)
            stopPoint = pos2transformed.scale(svs.sizeBorderless)

        startPoint.x += svs.centerX
        startPoint.y += svs.centerY
        stopPoint.x += svs.centerX
        stopPoint.y += svs.centerY

        svs.ctx.append(draw.Line(startPoint.x, startPoint.y, stopPoint.x, stopPoint.y, 
            stroke=svs.solidColor, stroke_opacity=svs.opacity / 4, stroke_width=SV_STROKE_WIDTH))


@dataclass
class SkyMeridian(SkyObject):
    normal: Vector

    def draw(self, svs: SkyViewState):

        normalTransformed = self.normal.transformByQuaternion(
            svs.quaternion).scale(svs.sizeBorderless)
        
        majorAxisLength = svs.sizeBorderless
        minorAxisLength = abs(normalTransformed.getCosineDistance(Vector(0, 0, 1))) * svs.sizeBorderless

        normalCollapsed = normalTransformed.collapseToXY()

        negator = -1 if (normalCollapsed.y > 0) else 1

        angle = positiveModulo(
            0 if normalCollapsed.getLength() == 0 else (
                normalCollapsed.getAngleTo(Vector(-1, 0, 0)) * negator
            ),
            math.pi
        )

        startAngle = - math.pi / 2
        stopAngle = math.pi / 2

        if ((normalTransformed.z * normalTransformed.x > 0 and angle >= math.pi / 2) or (normalTransformed.z * normalTransformed.x < 0 and angle < math.pi / 2)):
            startAngle += math.pi
            stopAngle  += math.pi
        
        svs.draw_ellipse(
            centerX = svs.centerX,
            centerY = svs.centerY,
            radiusX = minorAxisLength,
            radiusY = majorAxisLength,
            angle = angle,
            startAngle = startAngle,
            stopAngle = stopAngle
        )


@dataclass
class SkyParallel(SkyObject):
    latitude: float

    def __post_init__(self):
        self.positionVector = Vector(0, -math.sin(self.latitude), 0)

    def draw(self, svs: SkyViewState):
        normalTransformed = Vector(0, -1, 0).transformByQuaternion(svs.quaternion)

        majorAxisLength = math.cos(self.latitude) * svs.sizeBorderless
        minorAxisLength = abs(normalTransformed.getCosineDistance(Vector(0, 0, 1))) * math.cos(self.latitude) * svs.sizeBorderless

        normalCollapsed = normalTransformed.collapseToXY()

        positionTransformed = self.positionVector.transformByQuaternion(svs.quaternion).scale(svs.sizeBorderless)

        negator = -1 if (normalCollapsed.y > 0) else 1

        angle = positiveModulo(
            0 if normalCollapsed.getLength() == 0 else normalCollapsed.getAngleTo(Vector(-1, 0, 0)) * negator,
            math.pi
        )

        axisTilt = math.pi / 2 - Vector(0, -1, 0).transformByQuaternion(svs.quaternion).getAngleTo(Vector(0, 0, 1))

        versin = math.cos(self.latitude + axisTilt) / math.cos(axisTilt)


        if (versin < 0):
            angleSubtended = 0
        elif (versin > 2 * math.cos(self.latitude)):
            angleSubtended = math.pi
        else:
            angleSubtended = math.acos(1 - versin / math.cos(self.latitude))

        startAngle = -angleSubtended
        stopAngle = angleSubtended

        if normalTransformed.z * normalTransformed.y < 0:
            startAngle += math.pi
            stopAngle += math.pi

        svs.draw_ellipse(
            centerX = svs.centerX + positionTransformed.x,
            centerY = svs.centerY + positionTransformed.y,
            radiusX = minorAxisLength,
            radiusY = majorAxisLength,
            angle = angle,
            startAngle = startAngle,
            stopAngle = stopAngle
        )


