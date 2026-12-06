#pragma once

#include <cstddef>
#include <cstdint>
#include <deque>
#include <mutex>
#include <new>
#include <optional>
#include <vector>

namespace recorder {

struct Frame {
    static constexpr std::size_t kMaxAllocationBytes = 64U * 1024U * 1024U;

    std::int64_t timestamp = 0;
    std::vector<std::byte> payload;

    static std::optional<Frame> allocate(
        std::size_t payload_bytes,
        std::size_t max_bytes,
        std::int64_t timestamp) {
        if (payload_bytes > max_bytes || payload_bytes > kMaxAllocationBytes) {
            return std::nullopt;
        }

        try {
            Frame frame;
            frame.timestamp = timestamp;
            frame.payload.resize(payload_bytes);
            return frame;
        } catch (const std::bad_alloc&) {
            return std::nullopt;
        }
    }
};

class BoundedFrameQueue {
public:
    BoundedFrameQueue(std::size_t max_bytes, std::size_t max_frames);

    bool try_push(Frame frame);
    std::optional<Frame> try_pop();

    std::size_t size() const;
    std::size_t queued_bytes() const;
    std::size_t dropped_frames() const;
    std::size_t rejected_frames() const;

private:
    const std::size_t max_bytes_;
    const std::size_t max_frames_;
    mutable std::mutex mutex_;
    std::deque<Frame> frames_;
    std::size_t queued_bytes_ = 0;
    std::size_t dropped_frames_ = 0;
    std::size_t rejected_frames_ = 0;
};

}  // namespace recorder
