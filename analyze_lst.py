import math
import matplotlib.pyplot as plt

def get_julian_date(year, month, day):
        
    # NOTE: Taken from https://www.localsiderealtime.com/

    y = year
    m = month
    d = day

    if m == 1 or m == 2:
        y = y - 1
        m = m + 12

    A = math.floor(y / 100)
    B = 2 - A + math.floor(A / 4)
    C = math.floor(365.25 * y)
    D = math.floor(30.6001 * (m + 1))
    
    return B + C + D + d + 1720994.5

def get_global_sidereal_time(year, month, day, hour, minute, second):

    # NOTE: Taken from https://www.localsiderealtime.com/

    julian_date = get_julian_date(year, month, day)
    hours = ((second / 60) + minute) / 60 + hour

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

def main():

    def get_gst(year):

        month_days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

        if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0):
            month_days[1] = 29

        dates = []

        for month in range(len(month_days)):
            for day in range(month_days[month]):
                dates.append([month + 1, day + 1])

        GST = [
            # get_global_sidereal_time(year, month, day, 17, 17, 0)
            get_global_sidereal_time(year, month, day, 0, 0, 0)
            for month, day in dates
        ]

        return GST
    
    def approx_gst():
        hour = 0
        return [(doy * 24 / 365 - 17.28 + hour) % 24 for doy in range(365)]

    for year in range(2023, 2024):
        plt.plot(get_gst(year))
    plt.plot(approx_gst())
    plt.show()


### GST APPROXIMATION (hour = UTC hour)
#        /                 24               \
# GST = ( DAY_OF_YEAR * ----- - 17.28 + hour )  % 24
#        \                365               /
#
# LST = GST + LONGITUDE / 15
#

def approximate_lst():
    lon = -78
    from datetime import datetime
    now = datetime.utcnow()
    
    if now.month == 1:
        doy = now.day
    elif now.month == 2:
        doy = now.day + 31
    else:
        doy = math.floor((now.month + 1) * 30.6) - 63 + now.day

    hour = now.hour + now.minute / 60 + now.second / 3600

    approx_lst = (doy * 24 / 365 - 17.28 + hour + lon / 15) % 24

    approx_lst = (approx_lst + 24) % 24

    print(f"{approx_lst:.2f}")

if __name__ == "__main__":
    # main()
    approximate_lst()

