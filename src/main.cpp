#include <iostream>
#include "renderer.h"
#include "xr_interface.h"

int main(int argc, char** argv)
{
    std::cout << "Initializing Equipement Fove0 Application" << std::endl;
    
    // Initialize XR Interface
    XRInterface xrInterface;
    if (!xrInterface.initialize())
    {
        std::cerr << "Failed to initialize XR Interface" << std::endl;
        return -1;
    }
    
    // Initialize Renderer
    Renderer renderer;
    if (!renderer.initialize())
    {
        std::cerr << "Failed to initialize Renderer" << std::endl;
        return -1;
    }
    
    // Main loop
    while (xrInterface.isRunning())
    {
        if (!xrInterface.pollEvents())
            break;
        
        renderer.render();
    }
    
    renderer.shutdown();
    xrInterface.shutdown();
    
    std::cout << "Application shutdown successfully" << std::endl;
    return 0;
}
