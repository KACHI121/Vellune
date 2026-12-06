#include "core/bounded_frame_queue.h"

#include <stdexcept>

namespace recorder {

BoundedFrameQueue::BoundedFrameQueue(std::size_t max_bytes, std::size_t max_frames)
    : max_bytes_(max_bytes), max_frames_(max_frames) {
    if (max_bytes_ == 0 || max_frames_ == 0) {
        throw std::invalid_argument("frame queue limits must be greater than zero");
    }
}

bool BoundedFrameQueue::try_push(Frame frame) {
    const std::size_t frame_bytes = frame.payload.size();
    std::lock_guard lock(mutex_);

    if (frame_bytes > max_bytes_) {
        ++rejected_frames_;
        return false;
    }

    if (frames_.size() >= max_frames_ || queued_bytes_ > max_bytes_ - frame_bytes) {
        ++dropped_frames_;
        return false;
    }

    queued_bytes_ += frame_bytes;
    frames_.push_back(std::move(frame));
    return true;
}

std::optional<Frame> BoundedFrameQueue::try_pop() {
    std::lock_guard lock(mutex_);

    if (frames_.empty()) {
        return std::nullopt;
    }

    Frame frame = std::move(frames_.front());
    frames_.pop_front();
    queued_bytes_ -= frame.payload.size();
    return frame;
}

std::size_t BoundedFrameQueue::size() const {
    std::lock_guard lock(mutex_);
    return frames_.size();
}

std::size_t BoundedFrameQueue::queued_bytes() const {
    std::lock_guard lock(mutex_);
    return queued_bytes_;
}

std::size_t BoundedFrameQueue::dropped_frames() const {
    std::lock_guard lock(mutex_);
    return dropped_frames_;
}

std::size_t BoundedFrameQueue::rejected_frames() const {
    std::lock_guard lock(mutex_);
    return rejected_frames_;
}

}  // namespace recorder
