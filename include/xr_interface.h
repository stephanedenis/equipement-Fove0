#pragma once

#include <openxr/openxr.h>
#include <vector>

class XRInterface
{
public:
    XRInterface();
    ~XRInterface();
    
    bool initialize();
    bool pollEvents();
    void shutdown();
    
    XrSession getSession() const { return xrSession; }
    bool isRunning() const { return running; }
    
private:
    XrInstance xrInstance;
    XrSession xrSession;
    XrSystemId xrSystemId;
    bool running;
    
    bool initializeInstance();
    bool initializeSystem();
    bool createSession();
};
