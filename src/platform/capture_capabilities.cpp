#include "platform/capture_capabilities.h"

#include <algorithm>
#include <cctype>

namespace recorder {
namespace {

std::string lowercase(std::string value) {
    std::transform(value.begin(), value.end(), value.begin(), [](unsigned char character) {
        return static_cast<char>(std::tolower(character));
    });
    return value;
}

SessionType detect_session_type(const RuntimeEnvironment& environment) {
    const std::string session_type = lowercase(environment.session_type);

    if (session_type == "wayland" || (!environment.wayland_display.empty() && session_type.empty())) {
        return SessionType::Wayland;
    }

    if (session_type == "x11" || (!environment.x11_display.empty() && session_type.empty())) {
        return SessionType::X11;
    }

    return SessionType::Unknown;
}

}  // namespace

CaptureCapabilities detect_capture_capabilities(const RuntimeEnvironment& environment) {
    CaptureCapabilities capabilities;
    capabilities.session_type = detect_session_type(environment);

    if (capabilities.session_type == SessionType::Wayland
        && !environment.wayland_display.empty()
        && environment.pipewire_available
        && environment.portal_available) {
        capabilities.preferred_backend = CaptureBackend::PortalPipeWire;
        capabilities.can_capture = true;
        return capabilities;
    }

    if (capabilities.session_type == SessionType::X11 && !environment.x11_display.empty()) {
        capabilities.preferred_backend = CaptureBackend::X11;
        capabilities.can_capture = true;
    }

    return capabilities;
}

}  // namespace recorder
