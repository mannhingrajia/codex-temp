"""
Helper library that allows us to ensure any gps coordinates we have are in the correct format.
This is just extra insurance that we never make the wrong assumption about the format of the gps coordinates we're
working with.
"""

# constants for the RC field. Change to competition field.
ubc_field = True

if ubc_field:
    BOTTOM_LAT = 49.25797
    TOP_LAT = 49.25912
    LEFT_LONG = -123.24309
    RIGHT_LONG = -123.24157
else:
    # van nuys field
    TOP_LAT = 34.177924
    BOTTOM_LAT = 34.171923
    LEFT_LONG = -118.483398
    RIGHT_LONG = -118.476661


def gps_make_sense(lat, long):
    """Check if gps prediction is within the vicinity of the RC field"""

    if BOTTOM_LAT < lat < TOP_LAT and LEFT_LONG < long < RIGHT_LONG:
        return True
    return False


def lat_long_to_degrees_not_e7(lat, long):
    """Guarantee output is in degrees (eg. 32.aaa, -97.bbb)"""
    adj_lat = lat
    adj_long = long

    if abs(lat) > 1e7:
        adj_lat /= 1e7
    if abs(long) > 1e7:
        adj_long /= 1e7

    return adj_lat, adj_long


def lat_long_to_degrees_e7(lat, long):
    """Guarantee output is in degreesE7 (eg. 32bbbbbbbb, -97bbbbbbbb)"""
    adj_lat = lat
    adj_long = long

    if abs(lat) < 1e7:
        adj_lat *= 1e7
    if abs(long) < 1e7:
        adj_long *= 1e7

    return adj_lat, adj_long


if __name__ == "__main__":
    print(gps_make_sense(23234, -342342))  # should be False
    print(gps_make_sense(32.610, -97.484))  # should be True
    print(lat_long_to_degrees_not_e7(32.3423, -79.34234))
    print(lat_long_to_degrees_not_e7(32.3423e7, -79.34234e7))
    print(lat_long_to_degrees_e7(32.3423, -79.34234))
    print(lat_long_to_degrees_e7(32.3423e7, -79.34234e7))
