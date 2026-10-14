import pyrealsense2 as rs

ctx = rs.context()
devices = ctx.query_devices()
if len(devices) == 0:
    print("未检测到 RealSense 设备，请检查USB连接")
else:
    dev = devices[0]
    print(f"设备：{dev.get_info(rs.camera_info.name)}")
    print("\n彩色流支持的格式：")
    sensors = dev.query_sensors()
    for sensor in sensors:
        for profile in sensor.get_stream_profiles():
            if profile.stream_type() == rs.stream.color:
                vp = profile.as_video_stream_profile()
                print(f"  {vp.width()}x{vp.height()} @ {vp.fps()}fps  {vp.format()}")