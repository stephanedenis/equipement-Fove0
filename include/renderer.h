#pragma once

#include <glm/glm.hpp>
#include <memory>

class Renderer
{
public:
    Renderer();
    ~Renderer();
    
    bool initialize();
    void render();
    void shutdown();
    
private:
    unsigned int VAO, VBO, EBO;
    unsigned int shaderProgram;
    
    unsigned int createShaderProgram(const char* vertexSource, const char* fragmentSource);
};
