"""
Super simple adapter that outputs an extended m3u8 formatted string from a Timeline.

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

#import json
import opentimelineio as otio
import os

# def read_from_string(input_str):
#     data = json.loads(input_str)
#     timeline_name = data['timeline']['name']
#     track_name = data['track']['name']
#     clip_data = data['clip']
#     timeline = otio.schema.Timeline(timeline_name)
#     track = otio.schema.Track(track_name)
#     clip = otio.schema.Clip(
#         clip_data['name'],
#         source_range=otio.opentime.TimeRange(
#             otio.opentime.RationalTime(clip_data['in'], clip_data['rate']),
#             otio.opentime.RationalTime(clip_data['out'], clip_data['rate'])
#         )
#     )
#     timeline.tracks.append(track)
#     track.append(clip)
#     return timeline

file_version = 7

def clip_start(clip):
    return clip.trimmed_range_in_parent().start_time

def flatten_m3u8_file(URL: str):
    description = f"# Flattened {URL}\n"
    file_contents = "# TODO"
    return description + file_contents

def write_tracks_list_to_string(playlist_name: str, tracks_list):
    """
    Turn a list of Tracks into a very simple M3U8 file.
    """
    # Merge the clips in the list of tracks to a single list of clips, sorted on the start
    # time of each audio clip, and output as a single m3u8 file.
    all_clips = []
    for track in tracks_list:
        all_clips.extend(track.find_clips())
    total_duration = 0
    m3u8_playlist = ""
    for clip in sorted(all_clips, key=clip_start):
        if clip.media_reference is not None:
            # TODO Should this be rounded to the nearest second?
            duration = otio.opentime.to_seconds(clip.source_range.duration)
            total_duration += duration
            start_time = otio.opentime.to_seconds(clip.source_range.start_time)
            display_title = clip.name
            m3u8_playlist += f"#EXT-X-DISCONTINUITY\n"
            # f'#EXT-X-KEY:{key}'
            # f'#EXT-X-MAP:URI="{url}"'
            m3u8_playlist += f"#EXTINF:{duration},{display_title}\n"
            m3u8_playlist += f"#EXT-X-START:TIME-OFFSET={start_time}\n"
            m3u8_playlist += f"#EXT-X-TARGETDURATION:{duration}\n"
            # Check if the file referred to is a m3u8 file itself, if so, it needs flattening.
            _, file_extension = os.path.splitext(clip.media_reference.target_url)
            if file_extension == '.m3u8':
                m3u8_playlist += flatten_m3u8_file(clip.media_reference.target_url) + "\n"
            else:
                m3u8_playlist += clip.media_reference.target_url + "\n"
    m3u8_playlist += "#EXT-X-ENDLINE\n"
    m3u8_playlist_header = f"#EXTM3U\n#EXT-X-VERSION:{file_version}\n#PLAYLIST:{playlist_name}\n#EXTDURATION:{total_duration}\n"
    return m3u8_playlist_header + m3u8_playlist

def write_to_string(input_otio):
    """
    Turn a single track timeline into a very simple M3U8 file.
    """
    if len(input_otio.tracks) != 1:
        raise Exception("This adapter does not support multiple tracks.")
    return write_tracks_list_to_string(input_otio.name, [input_otio.tracks[0]])
