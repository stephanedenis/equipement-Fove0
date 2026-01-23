cmake_minimum_required(VERSION 3.15)
project(Equipement-Fove0 CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

# Find packages
find_package(OpenGL REQUIRED)
find_package(glfw3 3.3 REQUIRED)
find_package(glm REQUIRED)

# OpenXR SDK (adjust path as needed)
set(OPENXR_SDK_PATH "/usr/include/openxr" CACHE PATH "OpenXR SDK include path")

# Main executable
add_executable(fove0-app
    src/main.cpp
    src/renderer.cpp
    src/xr_interface.cpp
)

# Include directories
target_include_directories(fove0-app PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
    ${OPENXR_SDK_PATH}
)

# Link libraries
target_link_libraries(fove0-app PRIVATE
    OpenGL::GL
    glfw
    glm::glm
    openxr_loader
)

# Compiler flags
if(MSVC)
    target_compile_options(fove0-app PRIVATE /W4)
else()
    target_compile_options(fove0-app PRIVATE -Wall -Wextra -Wpedantic)
endif()
