import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from screen_recorder.backend import (
    AudioMode,
    CaptureScope,
    DisplayInfo,
    AudioAvailability,
    RecordingProfile,
    PortalStream,
    audio_mode_available,
    build_gstreamer_pipeline,
    build_wayland_gstreamer_pipeline,
    portal_streams_match_displays,
    recover_partial_recording,
    is_wayland_session,
    select_displays,
    validate_output_directory,
    validate_recording_file,
)


class RecorderBackendTests(unittest.TestCase):
    def setUp(self):
        self.displays = (
            DisplayInfo("Built-in display", 0, 0, 1920, 1080, True),
            DisplayInfo("External display", 1920, 0, 2560, 1440, False),
        )

    def test_selects_only_the_second_display(self):
        selected = select_displays(self.displays, CaptureScope.SECONDARY)

        self.assertEqual(selected, (self.displays[1],))

    def test_selects_both_displays_for_combined_capture(self):
        selected = select_displays(self.displays, CaptureScope.ALL)

        self.assertEqual(selected, self.displays)

    def test_second_display_scope_is_empty_when_no_second_display_exists(self):
        selected = select_displays((self.displays[0],), CaptureScope.SECONDARY)

        self.assertEqual(selected, ())

    def test_video_only_pipeline_has_bounded_queues(self):
        pipeline = build_gstreamer_pipeline(
            self.displays[0],
            AudioMode.NONE,
            Path("/tmp/recording.webm"),
        )

        self.assertIn("ximagesrc", pipeline)
        self.assertIn("startx=0", pipeline)
        self.assertIn("starty=0", pipeline)
        self.assertIn("max-size-buffers=4", pipeline)
        self.assertIn("max-size-bytes=33554432", pipeline)
        self.assertNotIn("pulsesrc", pipeline)

    def test_combined_audio_pipeline_has_microphone_and_pc_inputs(self):
        pipeline = build_gstreamer_pipeline(
            self.displays[0],
            AudioMode.BOTH,
            Path("/tmp/recording.webm"),
        )

        self.assertEqual(pipeline.count("pulsesrc"), 2)
        self.assertIn("audiomixer name=mixer", pipeline)
        self.assertIn("device=default", pipeline)
        self.assertIn("device=@DEFAULT_MONITOR@", pipeline)
        self.assertIn("webmmux name=mux", pipeline)

    def test_wayland_pipeline_targets_pipewire_stream_and_keeps_video_queue_bounded(self):
        stream = PortalStream(42, "1234", (0, 0), (1920, 1080))

        pipeline = build_wayland_gstreamer_pipeline(
            self.displays[0],
            AudioMode.NONE,
            Path("/tmp/recording.webm"),
            (stream,),
            (7,),
        )

        self.assertIn("pipewiresrc fd=7 target-object=1234", pipeline)
        self.assertIn("max-size-buffers=4", pipeline)
        self.assertIn("max-size-bytes=33554432", pipeline)
        self.assertNotIn("ximagesrc", pipeline)

    def test_wayland_pipeline_composites_multiple_monitors(self):
        streams = (
            PortalStream(42, "1234", (0, 0), (1920, 1080)),
            PortalStream(43, "5678", (1920, 0), (2560, 1440)),
        )

        pipeline = build_wayland_gstreamer_pipeline(
            DisplayInfo("Combined", 0, 0, 4480, 1440, True),
            AudioMode.BOTH,
            Path("/tmp/recording.webm"),
            streams,
            (7, 8),
        )

        self.assertIn("compositor name=video_compositor", pipeline)
        self.assertIn("sink_0::xpos=0", pipeline)
        self.assertIn("sink_1::xpos=1920", pipeline)
        self.assertEqual(pipeline.count("pipewiresrc"), 2)
        self.assertIn("audiomixer name=mixer", pipeline)
        self.assertIn("max-size-buffers=8", pipeline)

    def test_pipeline_rejects_an_invalid_display_size(self):
        invalid_display = DisplayInfo("Invalid", 0, 0, 0, 1080, True)

        with self.assertRaises(ValueError):
            build_gstreamer_pipeline(
                invalid_display,
                AudioMode.MICROPHONE,
                Path("/tmp/recording.webm"),
            )

    def test_microphone_mode_only_requires_a_microphone(self):
        availability = AudioAvailability(True, False, "PC audio unavailable")

        self.assertTrue(audio_mode_available(AudioMode.MICROPHONE, availability))
        self.assertFalse(audio_mode_available(AudioMode.BOTH, availability))

    def test_system_mode_only_requires_pc_audio(self):
        availability = AudioAvailability(False, True, "Microphone unavailable")

        self.assertTrue(audio_mode_available(AudioMode.SYSTEM, availability))
        self.assertFalse(audio_mode_available(AudioMode.BOTH, availability))

    def test_wayland_display_is_detected_without_a_session_type(self):
        self.assertTrue(is_wayland_session("", "wayland-0"))
        self.assertFalse(is_wayland_session("x11", "wayland-0"))

    def test_recording_profile_scales_video_without_exceeding_limits(self):
        profile = RecordingProfile(max_width=1280, max_height=720, capture_cursor=False)
        pipeline = build_gstreamer_pipeline(self.displays[0], AudioMode.NONE, Path("/tmp/recording.webm"), profile)

        self.assertIn("show-pointer=false", pipeline)
        self.assertIn("video/x-raw,width=1280,height=720", pipeline)

    def test_portal_streams_can_confirm_the_requested_display_set(self):
        streams = (
            PortalStream(42, "1234", (0, 0), (1920, 1080)),
            PortalStream(43, "5678", (1920, 0), (2560, 1440)),
        )

        self.assertTrue(portal_streams_match_displays(streams, self.displays))
        self.assertFalse(portal_streams_match_displays(streams[:1], self.displays))

    def test_output_directory_preflight_and_partial_recovery(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)
            ready, detail = validate_output_directory(path, minimum_free_bytes=1)
            self.assertTrue(ready, detail)
            ready, detail = validate_output_directory(path, minimum_free_bytes=10**18)
            self.assertFalse(ready)
            self.assertIn("free", detail)
            partial = path / ".Screen Recording.webm.part"
            partial.write_bytes(b"partial")
            recovered = recover_partial_recording(partial)
            self.assertIsNotNone(recovered)
            self.assertTrue(recovered.exists())
            self.assertFalse(partial.exists())

    def test_playback_validation_reports_missing_recording(self):
        valid, detail = validate_recording_file(Path("/tmp/does-not-exist.webm"))

        self.assertFalse(valid)
        self.assertIn("does not exist", detail)


if __name__ == "__main__":
    unittest.main()
