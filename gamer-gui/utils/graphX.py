import numpy as np
import pandas as pd
import utm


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
    # Create a dataFrame for the points
    df = pd.DataFrame(
        [reference_point1, reference_point2, unknown_point],
        index=["reference_point1", "reference_point2", "unknown_point"],
    )

    # Create utm column for known points
    df["utm"] = df["gps"].apply(
        lambda x: utm.from_latlon(*x) if x[0] != None else [None, None, None, None]
    )

    # Calculate unit vectors
    utm_unitX = np.array(df.at["reference_point2", "utm"][:2]) - np.array(
        df.at["reference_point1", "utm"][:2]
    )
    utm_unitY = np.array([utm_unitX[1], -1 * utm_unitX[0]])
    pixel_unitX = np.array(df.at["reference_point2", "pixel"][:2]) - np.array(
        df.at["reference_point1", "pixel"][:2]
    )
    pixel_unitY = np.array([pixel_unitX[1], -1 * pixel_unitX[0]])

    # Compute utm and gps coords of unknown point
    coeffs = _get_linear_combination_coeffs(
        pixel_unitX,
        pixel_unitY,
        df.at["unknown_point", "pixel"],
        df.at["reference_point1", "pixel"],
    )
    df.at["unknown_point", "utm"] = _compute_unknown_point(
        utm_unitX, utm_unitY, *coeffs, df.at["reference_point1", "utm"]
    )
    df.at["unknown_point", "gps"] = utm.to_latlon(*df.at["unknown_point", "utm"])

    print(df.head())
    return df.at["unknown_point", "gps"]


def _compute_unknown_point(utm_unitX, utm_unitY, A, B, utm_origin):
    """
    Compute utm coord of the unknown point (easting, northing, zone number, zone letter) using pre-computed coeffs,
    utm unit vectors and an utm origin point.
    Equation:
        [easting, northing] = A * utm_unitX + B * utm_unitY + utm_origin
    Example:
        [easting, northing] = 0.264 * [-3.3, -1.86] + -0.764 * [-1.86, 3.3] + [482345.460, 5456234.052]
    """
    easting = A * utm_unitX[0] + B * utm_unitY[0] + utm_origin[0]
    northing = A * utm_unitX[1] + B * utm_unitY[1] + utm_origin[1]
    return easting, northing, utm_origin[2], utm_origin[3]


def _get_linear_combination_coeffs(
    pixel_unitX, pixel_unitY, pixel_target, pixel_origin
):
    """
    Solve for the linear combination coeffs (A, B) of the target pixel point using pixel unit vectors and
    an origin point in pixel units.
    Equation:
        pixel_target = A * pixel_unitX + B * pixel_unitY + pixel_origin
    Example:
        [2946, 1999] = A * [-7, 1339] + B * [-1339, 6] + [ 2006, 1128]
    """
    A = np.array([pixel_unitX, pixel_unitY])
    B = np.array([pixel_target[0] - pixel_origin[0], pixel_target[1] - pixel_origin[1]])
    coeffs = np.linalg.solve(A, B)
    return coeffs[0], coeffs[1]


if __name__ == "__main__":
    reference_point1 = {
        "gps": [49.258617694444446, -123.24263055555555],
        "pixel": [2025, 2339],
    }
    reference_point2 = {
        "gps": [49.25860086111111, -123.24267594444444],
        "pixel": [2000, 1125],
    }
    unknown_point = {"gps": [None, None], "pixel": [2946, 1999]}

    calculate_unknown_gps_point(reference_point1, reference_point2, unknown_point)
