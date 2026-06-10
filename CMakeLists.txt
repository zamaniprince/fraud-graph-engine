cmake_minimum_required(VERSION 3.10)

project(fraud_graph_engine)

set(CMAKE_CXX_STANDARD 17)

include_directories(include)

add_executable(engine
    src/main.cpp
    src/graph/graph.cpp
)