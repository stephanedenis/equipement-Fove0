# Equipement Fove0

VR/XR application using OpenXR and OpenGL

## Requirements

- C++17 compatible compiler (GCC/Clang/MSVC)
- CMake 3.15+
- OpenGL 4.5+
- OpenXR SDK
- GLFW3
- GLM

## Building

```bash
cd equipement-Fove0
mkdir -p build
cd build
cmake -DCMAKE_BUILD_TYPE=Debug ..
cmake --build .
```

## Running

```bash
./build/fove0-app
```

## Project Structure

```
├── src/                 # Source files
│   ├── main.cpp
│   ├── renderer.cpp
│   └── xr_interface.cpp
├── include/            # Header files
│   ├── renderer.h
│   └── xr_interface.h
├── libs/               # External libraries
├── build/              # Build directory (generated)
├── .vscode/            # VS Code configuration
└── CMakeLists.txt     # CMake build configuration
```

## VS Code Setup

This project is configured for VS Code with:
- C++ IntelliSense
- CMake Tools integration
- Debug support with GDB
- Task automation

## References

- [OpenXR Documentation](https://www.khronos.org/openxr/)
- [OpenGL Documentation](https://www.opengl.org/documentation/)
- [GLM Documentation](https://glm.g-truc.net/)
