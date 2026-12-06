#include "core/recording_controller.h"

namespace recorder {

RecordingState RecordingController::state() const {
    return state_;
}

bool RecordingController::begin_preparing() {
    if (state_ != RecordingState::Idle) {
        return false;
    }

    state_ = RecordingState::Preparing;
    return true;
}

bool RecordingController::mark_capture_started() {
    if (state_ != RecordingState::Preparing) {
        return false;
    }

    state_ = RecordingState::Recording;
    return true;
}

bool RecordingController::request_stop() {
    if (state_ != RecordingState::Recording) {
        return false;
    }

    state_ = RecordingState::Finalizing;
    return true;
}

bool RecordingController::mark_finalized() {
    if (state_ != RecordingState::Finalizing) {
        return false;
    }

    state_ = RecordingState::Completed;
    return true;
}

bool RecordingController::fail() {
    if (state_ == RecordingState::Idle || state_ == RecordingState::Completed || state_ == RecordingState::Error) {
        return false;
    }

    state_ = RecordingState::Error;
    return true;
}

bool RecordingController::reset() {
    if (state_ != RecordingState::Completed && state_ != RecordingState::Error) {
        return false;
    }

    state_ = RecordingState::Idle;
    return true;
}

}  // namespace recorder
