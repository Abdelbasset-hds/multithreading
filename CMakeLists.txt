cmake_minimum_required(VERSION 3.24)
project(tp_multithreading LANGUAGES CXX)

include(FetchContent)

set(CPR_ENABLE_SSL OFF CACHE BOOL "Enable HTTPS support in CPR")

FetchContent_Declare(
    json
    URL https://github.com/nlohmann/json/releases/download/v3.12.0/json.tar.xz
)
FetchContent_Declare(
    eigen
    URL https://gitlab.com/libeigen/eigen/-/archive/5.0.1/eigen-5.0.1.tar.gz
)
FetchContent_Declare(
    cpr
    URL https://github.com/libcpr/cpr/archive/refs/tags/1.15.1.tar.gz
)

FetchContent_MakeAvailable(json eigen cpr)
find_package(OpenMP REQUIRED COMPONENTS CXX)

add_executable(low_level low_level.cpp)
target_compile_features(low_level PRIVATE cxx_std_17)
target_link_libraries(low_level PRIVATE
    nlohmann_json::nlohmann_json
    Eigen3::Eigen
    cpr::cpr
    OpenMP::OpenMP_CXX
)