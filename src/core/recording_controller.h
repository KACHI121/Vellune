#pragma once

namespace recorder {

enum class RecordingState {
    Idle,
    Preparing,
    Recording,
    Finalizing,
    Completed,
    Error,
};

class RecordingController {
public:
    RecordingState state() const;

    bool begin_preparing();
    bool mark_capture_started();
    bool request_stop();
    bool mark_finalized();
    bool fail();
    bool reset();

private:
    RecordingState state_ = RecordingState::Idle;
};

}  // namespace recorder
