self.mav.request_data_stream_send(
    self.target_system,
    self.target_component,
    mavutil.mavlink.MAV_DATA_STREAM_ALL,
    10,
    1,
)
