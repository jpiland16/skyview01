import re, json
from dataclasses import dataclass
from sky_objects import SkyGreatCircleSegment, Star, SkyLineElement

CONST_REGEX = re.compile(r"([ \d]\d\.\d{5}) ([\+-]\d{2}\.\d{5}) (\w+)?(?: {1,2}(\w+))?")

@dataclass
class ConstellationBoundaryPoint:
    ra: float
    dec: float
    const1: str
    const2: str | None = None

@dataclass
class ConstellationBoundaryLine:
    decMin: float
    decMax: float
    ra: float

    def containsDec(self, dec: float) -> bool:
        return self.decMin <= dec and dec < self.decMax


def processStarRecord(record: str):
    s = record.split(",")
    ra = float(s[7])
    dec =  float(s[8])
    properName = s[6]
    bfName = s[5]
    mag = float(s[10])

    name =  bfName if (properName == "") else properName

    if re.match(r"\d[A-Z]", name[0:2]):
        name = name[0] + " " + name[1:]

    if re.match(r"\d\d[A-Z]", name[0:3]):
        name = name[0:2] + " " + name[2:]

    return Star(ra, dec, mag, name)

def processConstBndPtRecord(record):
    matches = CONST_REGEX.match(record).groups()
    return ConstellationBoundaryPoint(float(matches[0]), float(matches[1]), matches[2], matches[3])

def loadHYG():
    star_list: list[Star] = []
    with open("data/hygfull2.csv", "r") as file:
        for line in file.read().splitlines()[1:]:
            star = processStarRecord(line)
            star_list.append(star)
    return star_list

def loadConstBnd():
    constBndLines: dict[str, ConstellationBoundaryLine] = {}
    with open("data/constbnd.dat.txt", "r") as file:
        points = [processConstBndPtRecord(line) for line in file.read().splitlines()]
        for point1, point2 in zip(points[:-1], points[1:]):
            if point2.const2 is None:
                # starting new constellation
                continue
            if point1.ra == point2.ra:
                decMin = min(point1.dec, point2.dec)
                decMax = max(point1.dec, point2.dec)
                if point1.const1 not in constBndLines:
                    constBndLines[point1.const1] = []
                constBndLines[point1.const1].append(
                    ConstellationBoundaryLine(
                        decMin, decMax, point1.ra
                    )
                )
    return constBndLines

def loadConstLines():
    objects: list[SkyGreatCircleSegment] = []
    with open("data/constln.json", "r") as file:
        r = json.load(file)
        for name in r:
            lines = r[name]
            for points in lines:
                for i in range(len(points) - 1):
                    objects.append(SkyGreatCircleSegment(
                        points[i][0], points[i][1],
                        points[i+1][0], points[i+1][1]
                    ))
    return objects

def loadConstBnd2():
    objects: list[SkyLineElement] = []
    with open("data/bound_20_gen.txt", "r") as file:
        points = [processConstBndPtRecord(line) for line in file.read().splitlines()[:-1]]
        for i in range(len(points) - 1):
            point1 = points[i]
            point2 = points[i+1]
            if point2.const2 is None:
                continue
            objects.append(SkyLineElement(
                point1.ra, point1.dec,
                point2.ra, point2.dec,
                point2.const1, point2.const2
            ))
    return objects

def loadConstAbbrev():
    with open("data/abbrev.json", "r") as file:
        data = json.load(file)
    return data

if __name__ == "__main__":
    stars = loadHYG()
    bound = loadConstBnd()
    const_lines = loadConstLines()
    bound2 = loadConstBnd2()
    const_abbrev = loadConstAbbrev()

    print(len(stars), len(bound), len(const_lines), len(bound2))

