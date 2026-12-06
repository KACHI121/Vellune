#pragma once

#include <string>

namespace recorder {

enum class SessionType {
    Unknown,
    Wayland,
    X11,
};

enum class CaptureBackend {
    None,
    PortalPipeWire,
    X11,
};

struct RuntimeEnvironment {
    std::string session_type;
    std::string wayland_display;
    std::string x11_display;
    bool pipewire_available = false;
    bool portal_available = false;
};

struct CaptureCapabilities {
    SessionType session_type = SessionType::Unknown;
    CaptureBackend preferred_backend = CaptureBackend::None;
    bool can_capture = false;
};

CaptureCapabilities detect_capture_capabilities(const RuntimeEnvironment& environment);

}  // namespace recorder
