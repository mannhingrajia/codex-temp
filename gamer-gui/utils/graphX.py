import numpy as np
import utm

EASTING = 0
NORTHING = 1
ZONE_NUM = 2
ZONE_INT = 3
X = 0
Y = 1
LAT = 0
LONG = 1


def calculate_unknown_gps_point(reference_point1, reference_point2, unknown_point):
    """
    Compute the gps coordinates of an unknown composite image point given two existing reference points.
    This method works for calculating the target gps point as well as the top/bottom left/right
    corner points of an image.

    Parameters:
        reference_point1: reference point with known pixel and gps values
        reference_point2: reference point with known pixel and gps values
        unknown_point: point with known pixel but unknown gps values

        Example point:
        point = {
            'gps': [49.258617694444446, -123.24263055555555],
            'pixel': [2025, 2339],
        }

    Returns:
        The gps coords of the unknown point as [lat, long]
    """
    # Unpack ref and unknown points
    utm_ref1 = utm.from_latlon(
        reference_point1["gps"][LAT], reference_point1["gps"][LONG]
    )
    utm_ref2 = utm.from_latlon(
        reference_point2["gps"][LAT], reference_point2["gps"][LONG]
    )
    pixel_ref1 = reference_point1["pixel"]
    pixel_ref2 = reference_point2["pixel"]
    pixel_unknown = unknown_point["pixel"]

    # Define unit vectors in utm and pixel space
    utm_unit1 = np.array(
        [utm_ref2[EASTING] - utm_ref1[EASTING], utm_ref2[NORTHING] - utm_ref1[NORTHING]]
    )
    utm_unit2 = np.array([utm_unit1[NORTHING], -1 * utm_unit1[EASTING]])
    pixel_unit1 = np.array(
        [pixel_ref2[X] - pixel_ref1[X], pixel_ref2[Y] - pixel_ref1[Y]]
    )
    pixel_unit2 = np.array([pixel_unit1[Y], -1 * pixel_unit1[X]])

    # Compute utm and gps coords of unknown point
    coeffs = _get_linear_combination_coeffs(
        pixel_unit1,
        pixel_unit2,
        pixel_unknown,
        pixel_ref1,
    )

    utm_unknown = _compute_unknown_point(utm_unit1, utm_unit2, *coeffs, utm_ref1)
    gps_unknown = utm.to_latlon(*utm_unknown)
    return gps_unknown


def _compute_unknown_point(utm_unit1, utm_unit2, A, B, utm_origin):
    """
    Compute utm coord of the unknown point (easting, northing, zone number, zone letter) using pre-computed coeffs,
    utm unit vectors and an utm origin point.
    Equation:
        [easting, northing] = A * utm_unitX + B * utm_unitY + utm_origin
    Example:
        [easting, northing] = 0.264 * [-3.3, -1.86] + -0.764 * [-1.86, 3.3] + [482345.460, 5456234.052]
    """
    easting = A * utm_unit1[EASTING] + B * utm_unit2[EASTING] + utm_origin[EASTING]
    northing = A * utm_unit1[NORTHING] + B * utm_unit2[NORTHING] + utm_origin[NORTHING]
    return easting, northing, utm_origin[ZONE_NUM], utm_origin[ZONE_INT]


def _get_linear_combination_coeffs(
    pixel_unit1, pixel_unit2, pixel_target, pixel_origin
):
    """
    Solve for the linear combination coeffs (A, B) of the target pixel point using pixel unit vectors and
    an origin point in pixel units.
    Equation:
        pixel_target = A * pixel_unitX + B * pixel_unitY + pixel_origin
    Example:
        [2946, 1999] = A * [-7, 1339] + B * [-1339, 6] + [ 2006, 1128]
    """
    A = np.array([pixel_unit1, pixel_unit2])
    B = np.array([pixel_target[X] - pixel_origin[X], pixel_target[Y] - pixel_origin[Y]])
    coeffs = np.linalg.solve(A, B)
    return coeffs[0], coeffs[1]


if __name__ == "__main__":
    # Example usage
    reference_point1 = {
        "gps": [49.258617694444446, -123.24263055555555],
        "pixel": [2025, 2339],
    }
    reference_point2 = {
        "gps": [49.25860086111111, -123.24267594444444],
        "pixel": [2000, 1125],
    }
    unknown_point = {"gps": [None, None], "pixel": [2946, 1999]}

    prediction = calculate_unknown_gps_point(
        reference_point1, reference_point2, unknown_point
    )
    print(f"Prediction: {prediction}")
