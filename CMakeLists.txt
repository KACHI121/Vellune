cmake_minimum_required(VERSION 3.20)

project(linux_screen_recorder LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

option(SCREEN_RECORDER_BUILD_TESTS "Build core tests" ON)

add_library(screen_recorder_core STATIC
    src/core/bounded_frame_queue.cpp
    src/core/recording_controller.cpp
    src/platform/capture_capabilities.cpp
)

target_include_directories(screen_recorder_core
    PUBLIC
        ${CMAKE_CURRENT_SOURCE_DIR}/src
)

target_compile_options(screen_recorder_core
    PRIVATE
        -Wall
        -Wextra
        -Wpedantic
)

if(SCREEN_RECORDER_BUILD_TESTS)
    enable_testing()

    add_executable(screen_recorder_core_tests
        tests/core_tests.cpp
    )

    target_link_libraries(screen_recorder_core_tests
        PRIVATE
            screen_recorder_core
    )

    target_compile_options(screen_recorder_core_tests
        PRIVATE
            -Wall
            -Wextra
            -Wpedantic
    )

    add_test(NAME screen_recorder_core_tests COMMAND screen_recorder_core_tests)
endif()
