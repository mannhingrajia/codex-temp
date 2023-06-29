def gps_make_sense(lat, long):
    """Check if gps prediction is within the vicinity of the RC field"""
    TOP_LAT = 32.611377
    BOTTOM_LAT = 32.608774
    LEFT_LONG = -97.486525
    RIGHT_LONG = -97.483757
    if lat > BOTTOM_LAT and lat < TOP_LAT and long > LEFT_LONG and long < RIGHT_LONG:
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
