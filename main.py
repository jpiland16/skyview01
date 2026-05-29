import cv2
import math
import numpy as np
import drawsvg as draw
import matplotlib.pyplot as plt
from colorblend import get_background_image # type: ignore
from initialization import createMeridians, createParallels
from databases import loadHYG, loadConstBnd, loadConstBnd2, loadConstAbbrev, loadConstLines
from sky_objects import SkyObject, SkyViewState, SkyGreatCircleSegment
from geometry import Quaternion, get_current_quaternion, get_local_sidereal_string, get_global_sidereal_time
from constants import SV_DRAW_SIZE, SV_STROKE_WIDTH, SV_CROSSHAIR_SIZE, SV_CROSSHAIR_SPACE
from location import Location
from datetime import datetime
import datetime as dt
import msgspec

DRAW_HEIGHT = 1200
DRAW_WIDTH = 1920

DRAW_FILE = "sky.png"

def make_drawing(quaternion: Quaternion = None, draw_file = DRAW_FILE):
    """
    Creates a drawing of the sky and saves it as a PNG.
    """

    d = draw.Drawing(DRAW_WIDTH, DRAW_HEIGHT)
    
    # r = draw.Rectangle(80, 50, 500, 500, fill='#1248ff')
    # r.append_title("Our first rectangle")  # Add a tooltip
    # d.append(r)

    with open("location.json", "rb") as file:
        location = msgspec.json.decode(file.read(), type=Location)

    if quaternion is None:
        # quaternion = Quaternion.identity()
        quaternion = get_current_quaternion(location.lat, location.lon)


    svs = SkyViewState(quaternion, d,
                       centerX = DRAW_WIDTH // 2, centerY = DRAW_HEIGHT // 2)

    d.append(draw.Rectangle(0, 0, DRAW_WIDTH, DRAW_HEIGHT))
    d.append(draw.Circle(svs.centerX, svs.centerY, svs.sizeBorderless, stroke=svs.solidColor, stroke_width=2*SV_STROKE_WIDTH, fill_opacity=0, stroke_opacity=svs.opacity))

    # Cross hairs
    #region
    ch_opacity = svs.opacity

    # UP
    d.append(draw.Line(
        sx = svs.centerX, sy = svs.centerY - SV_CROSSHAIR_SPACE,
        ex = svs.centerX, ey = svs.centerY - SV_CROSSHAIR_SPACE - SV_CROSSHAIR_SIZE,
        stroke=svs.solidColor,
        stroke_width=SV_STROKE_WIDTH,
        stroke_opacity=ch_opacity
    ))
    # DN
    d.append(draw.Line(
        sx = svs.centerX, sy = svs.centerY + SV_CROSSHAIR_SPACE,
        ex = svs.centerX, ey = svs.centerY + SV_CROSSHAIR_SPACE + SV_CROSSHAIR_SIZE,
        stroke=svs.solidColor,
        stroke_width=SV_STROKE_WIDTH,
        stroke_opacity=ch_opacity
    ))
    # LF
    d.append(draw.Line(
        sx = svs.centerX- SV_CROSSHAIR_SPACE, sy = svs.centerY,
        ex = svs.centerX- SV_CROSSHAIR_SPACE - SV_CROSSHAIR_SIZE, ey = svs.centerY,
        stroke=svs.solidColor,
        stroke_width=SV_STROKE_WIDTH,
        stroke_opacity=ch_opacity
    ))
    # RT
    d.append(draw.Line(
        sx = svs.centerX + SV_CROSSHAIR_SPACE, sy = svs.centerY,
        ex = svs.centerX + SV_CROSSHAIR_SPACE + SV_CROSSHAIR_SIZE, ey = svs.centerY,
        stroke=svs.solidColor,
        stroke_width=SV_STROKE_WIDTH,
        stroke_opacity=ch_opacity
    ))
    #endregion

    def draw_text(x: float, y: float, text: str, anchor: str = "middle", font_size: int = 20):
        d.append(draw.Text(text, font_size, x = x, y = y, fill=svs.solidColor, fill_opacity=svs.opacity, font_family="Iosevka Fixed", text_anchor=anchor))

    utc_offset_seconds = datetime.now().timestamp() - datetime.utcnow().timestamp()

    utc_offset_hours = round(abs(utc_offset_seconds) / 3600)

    offset_text = ("+" if utc_offset_seconds > 0 else "-") + str(utc_offset_hours)

    draw_text(svs.centerX, 24, location.name + (f" (UTC{offset_text})"))
    draw_text(svs.centerX, 48, "UTC " + datetime.fromtimestamp(location.time).isoformat())
    draw_text(svs.centerX, 72, "NOW " + datetime.utcnow().isoformat())
    draw_text(svs.centerX, 96, f"LOC {location.lat} {location.lon} | LST {get_local_sidereal_string(location.lon)}")

    tz = datetime.now(dt.timezone.utc).astimezone()

    draw_text(svs.centerX, 1124, f"LAST UPDATE {datetime.now():%Y-%m-%d %H:%M:%S} {tz.tzname()} (UTC{offset_text})")
    

    objects: list[SkyObject] = []
    objects.extend(createMeridians())
    objects.extend(createParallels())
    objects.extend(loadConstLines())
    objects.extend(loadConstBnd2())

    stars = loadHYG()
    objects.extend([s for s in stars if s.magnitude < 6.5])

    for o in objects:
        o.draw(svs)

    # svs.draw_ellipse(
    #     centerX=500, 
    #     centerY=500,
    #     radiusX=250, 
    #     radiusY=250, 
    #     angle=0.5, 
    #     startAngle=0, 
    #     stopAngle=math.pi
    # )

    # svs.draw_ellipse(
    #     centerX=600, 
    #     centerY=500,
    #     radiusX=200, 
    #     radiusY=400, 
    #     angle=math.pi, 
    #     startAngle=0, 
    #     stopAngle=1.55*math.pi
    # )

    d.save_png(draw_file)

def main():

    make_drawing()

    background = get_background_image()
    image = plt.imread(DRAW_FILE)

    # Use alpha, since we are discarding it later
    # image[:, :, 0] *= image[:, :, 3]
    # image[:, :, 1] *= image[:, :, 3]
    # image[:, :, 2] *= image[:, :, 3]

    overlay = (image[:, :, :3] * 255).astype(np.uint8)

    cv2.add(
        background,
        overlay,
        background,
    )

    plt.imsave("background.png", background)
    


if __name__ == "__main__":
    main()
