from pymediainfo import MediaInfo

def print_video_metadata(path):
    media_info = MediaInfo.parse(path)
    for track in media_info.tracks:
        # TrackType bisa: “General”, “Video”, “Audio”, dll.
        print(f"--- {track.track_type} track ---")
        for k, v in track.to_data().items():
            print(f"{k:20}: {v}")
    print()

if __name__ == "__main__":
    print_video_metadata("REC_0001.mp4")