#include "core/bounded_frame_queue.h"
#include "core/recording_controller.h"
#include "platform/capture_capabilities.h"

#include <cassert>
#include <cstddef>
#include <iostream>
#include <vector>

namespace {

using recorder::BoundedFrameQueue;
using recorder::Frame;
using recorder::RecordingController;
using recorder::RecordingState;
using recorder::CaptureBackend;
using recorder::RuntimeEnvironment;
using recorder::SessionType;
using recorder::detect_capture_capabilities;

Frame make_frame(std::size_t bytes, std::int64_t timestamp) {
    Frame frame;
    frame.timestamp = timestamp;
    frame.payload.resize(bytes);
    return frame;
}

void queue_rejects_a_frame_larger_than_its_memory_budget() {
    BoundedFrameQueue queue(1024, 4);

    const bool accepted = queue.try_push(make_frame(1025, 0));

    assert(!accepted);
    assert(queue.size() == 0);
    assert(queue.queued_bytes() == 0);
    assert(queue.rejected_frames() == 1);
}

void frame_allocation_is_refused_before_memory_is_reserved() {
    const auto oversized = Frame::allocate(1025, 1024, 0);

    assert(!oversized.has_value());

    const auto frame = Frame::allocate(512, 1024, 7);

    assert(frame.has_value());
    assert(frame->timestamp == 7);
    assert(frame->payload.size() == 512);
}

void queue_never_exceeds_byte_or_frame_limits() {
    BoundedFrameQueue queue(1024, 2);

    assert(queue.try_push(make_frame(600, 1)));
    assert(queue.try_push(make_frame(400, 2)));
    assert(!queue.try_push(make_frame(100, 3)));

    assert(queue.size() == 2);
    assert(queue.queued_bytes() == 1000);
    assert(queue.dropped_frames() == 1);
}

void queue_pop_releases_memory_accounting() {
    BoundedFrameQueue queue(1024, 2);
    queue.try_push(make_frame(600, 1));

    const auto frame = queue.try_pop();

    assert(frame.has_value());
    assert(frame->timestamp == 1);
    assert(frame->payload.size() == 600);
    assert(queue.size() == 0);
    assert(queue.queued_bytes() == 0);
}

void controller_requires_a_valid_recording_lifecycle() {
    RecordingController controller;

    assert(controller.state() == RecordingState::Idle);
    assert(!controller.mark_capture_started());
    assert(controller.begin_preparing());
    assert(controller.state() == RecordingState::Preparing);
    assert(controller.mark_capture_started());
    assert(controller.state() == RecordingState::Recording);
    assert(controller.request_stop());
    assert(controller.state() == RecordingState::Finalizing);
    assert(controller.mark_finalized());
    assert(controller.state() == RecordingState::Completed);
    assert(controller.reset());
    assert(controller.state() == RecordingState::Idle);
}

void controller_can_enter_error_from_an_active_state() {
    RecordingController controller;

    assert(controller.begin_preparing());
    assert(controller.mark_capture_started());
    assert(controller.fail());
    assert(controller.state() == RecordingState::Error);
    assert(controller.reset());
    assert(controller.state() == RecordingState::Idle);
}

void wayland_uses_portal_and_pipewire_when_both_are_available() {
    const RuntimeEnvironment environment{
        .session_type = "wayland",
        .wayland_display = "wayland-0",
        .x11_display = ":0",
        .pipewire_available = true,
        .portal_available = true,
    };

    const auto capabilities = detect_capture_capabilities(environment);

    assert(capabilities.session_type == SessionType::Wayland);
    assert(capabilities.preferred_backend == CaptureBackend::PortalPipeWire);
    assert(capabilities.can_capture);
}

void wayland_does_not_fall_back_to_x11_when_portal_is_missing() {
    const RuntimeEnvironment environment{
        .session_type = "wayland",
        .wayland_display = "wayland-0",
        .x11_display = ":0",
        .pipewire_available = true,
        .portal_available = false,
    };

    const auto capabilities = detect_capture_capabilities(environment);

    assert(capabilities.session_type == SessionType::Wayland);
    assert(capabilities.preferred_backend == CaptureBackend::None);
    assert(!capabilities.can_capture);
}

void x11_uses_x11_capture_when_a_display_is_available() {
    const RuntimeEnvironment environment{
        .session_type = "x11",
        .wayland_display = "",
        .x11_display = ":0",
        .pipewire_available = false,
        .portal_available = false,
    };

    const auto capabilities = detect_capture_capabilities(environment);

    assert(capabilities.session_type == SessionType::X11);
    assert(capabilities.preferred_backend == CaptureBackend::X11);
    assert(capabilities.can_capture);
}

}  // namespace

int main() {
    queue_rejects_a_frame_larger_than_its_memory_budget();
    frame_allocation_is_refused_before_memory_is_reserved();
    queue_never_exceeds_byte_or_frame_limits();
    queue_pop_releases_memory_accounting();
    controller_requires_a_valid_recording_lifecycle();
    controller_can_enter_error_from_an_active_state();
    wayland_uses_portal_and_pipewire_when_both_are_available();
    wayland_does_not_fall_back_to_x11_when_portal_is_missing();
    x11_uses_x11_capture_when_a_display_is_available();
    std::cout << "core tests passed\n";
}
