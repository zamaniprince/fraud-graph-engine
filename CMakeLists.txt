cmake_minimum_required(VERSION 3.16)
project(fraud_graph_engine LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_executable(engine
    src/main.cpp
    src/graph/graph.cpp
    src/risk/risk_engine.cpp
)
target_include_directories(engine PRIVATE include)
