#include "xr_interface.h"
#include <iostream>

XRInterface::XRInterface() 
    : xrInstance(XR_NULL_HANDLE), 
      xrSession(XR_NULL_HANDLE),
      xrSystemId(XR_NULL_SYSTEM_ID),
      running(false)
{
}

XRInterface::~XRInterface()
{
    shutdown();
}

bool XRInterface::initialize()
{
    if (!initializeInstance())
        return false;
    
    if (!initializeSystem())
        return false;
    
    if (!createSession())
        return false;
    
    running = true;
    return true;
}

bool XRInterface::pollEvents()
{
    // Poll OpenXR events
    XrEventDataBuffer eventData = {};
    eventData.type = XR_TYPE_EVENT_DATA_BUFFER;
    
    while (xrPollEvent(xrInstance, &eventData) == XR_SUCCESS)
    {
        switch (eventData.type)
        {
            case XR_TYPE_EVENT_DATA_SESSION_STATE_CHANGED:
                // Handle session state change
                break;
            case XR_TYPE_EVENT_DATA_INSTANCE_LOSS_PENDING:
                running = false;
                break;
            default:
                break;
        }
    }
    
    return running;
}

void XRInterface::shutdown()
{
    if (xrSession != XR_NULL_HANDLE)
    {
        xrDestroySession(xrSession);
        xrSession = XR_NULL_HANDLE;
    }
    
    if (xrInstance != XR_NULL_HANDLE)
    {
        xrDestroyInstance(xrInstance);
        xrInstance = XR_NULL_HANDLE;
    }
}

bool XRInterface::initializeInstance()
{
    XrInstanceCreateInfo instanceCreateInfo = {XR_TYPE_INSTANCE_CREATE_INFO};
    strcpy(instanceCreateInfo.applicationInfo.applicationName, "Fove0");
    instanceCreateInfo.applicationInfo.apiVersion = XR_CURRENT_API_VERSION;
    
    return xrCreateInstance(&instanceCreateInfo, &xrInstance) == XR_SUCCESS;
}

bool XRInterface::initializeSystem()
{
    XrSystemGetInfo systemGetInfo = {XR_TYPE_SYSTEM_GET_INFO};
    systemGetInfo.formFactor = XR_FORM_FACTOR_HEAD_MOUNTED_DISPLAY;
    
    return xrGetSystem(xrInstance, &systemGetInfo, &xrSystemId) == XR_SUCCESS;
}

bool XRInterface::createSession()
{
    XrSessionCreateInfo sessionCreateInfo = {XR_TYPE_SESSION_CREATE_INFO};
    sessionCreateInfo.systemId = xrSystemId;
    
    return xrCreateSession(xrInstance, &sessionCreateInfo, &xrSession) == XR_SUCCESS;
}
