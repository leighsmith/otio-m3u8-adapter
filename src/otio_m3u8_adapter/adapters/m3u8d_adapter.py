"""
Simple adapter that outputs two extended m3u8 files from a Timeline for audio and video
tracks, and a master track that instructs to play audio and video simultaneously.

Ex:
#EXTM3U
#PLAYLIST: {input_otio.name}
#EXTINF:{duration},{display_title}
item.media_reference
#EXTINF:{duration},{display_title}
item.media_reference
#EXTINF:{duration},{display_title}
item.media_reference
"""

import opentimelineio as otio
import opentimelineio.exceptions
import os
from otio_m3u8_adapter.adapters.m3u8_adapter import write_tracks_list_to_string, file_version

def write_master_playlist_to_string(playlist_name, audio_playlist_filename: str, video_playlist_filename: str,
                                    video_resolution: dict = {'horizontal': 1280, 'vertical': 720 }):
    """
    Create a file with both the audio and video files referenced.
    """
    master_playlist_header = f"#EXTM3U\n#EXT-X-VERSION:{file_version}\n#EXT-X-INDEPENDENT-SEGMENTS\n\n"
    audio_description = f'#EXT-X-MEDIA:TYPE=AUDIO,GROUP-ID="aud",NAME="Session audio",LANGUAGE="en",DEFAULT=YES,AUTOSELECT=YES,CHANNELS="2",URI="{audio_playlist_filename}"\n\n'
    # TODO determine these parameters from the files.
    video_resolution_description = f'RESOLUTION={video_resolution["horizontal"]}x{video_resolution["vertical"]}'
    codecs_description = f'CODECS="avc1.4d401f,mp4a.40.2"'
    bandwidth = 3200000
    video_description = f'#EXT-X-STREAM-INF:BANDWIDTH={bandwidth},{video_resolution_description},{codecs_description},AUDIO="aud"\n{video_playlist_filename}\n'
    return master_playlist_header + audio_description + video_description

def write_to_file(input_otio, filepath):
    """
    Write two m3u8 files to the directory, for audio tracks, and video tracks, in clip
    start time order, then write the master playlist file combining them to play together.
    """
    # Create the directory using filepath
    if os.path.exists(filepath):
        raise opentimelineio.exceptions.OTIOError(f"'{filepath}' exists, will not overwrite.")
    os.mkdir(filepath)
    
    # Split out the audio and video tracks as two separate m3u8 tracks.
    playlist_filepath = os.path.join(filepath, "audio.m3u8")
    with open(playlist_filepath, 'w') as file_handle:
        file_handle.write(write_tracks_list_to_string(f"Audio tracks of {input_otio.name}", input_otio.audio_tracks()))
    playlist_filepath = os.path.join(filepath, "video.m3u8")
    with open(playlist_filepath, 'w') as file_handle:
        file_handle.write(write_tracks_list_to_string(f"Video tracks of {input_otio.name}", input_otio.video_tracks()))
    # Now write out a single master.m3u8 file to join the audio and video playlists together:
    master_filepath = os.path.join(filepath, "master.m3u8")
    with open(master_filepath, 'w') as file_handle:
        file_handle.write(write_master_playlist_to_string(f"Master playlist of {input_otio.name}", "audio.m3u8", "video.m3u8"))
