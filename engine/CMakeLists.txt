cmake_minimum_required(VERSION 3.21)
project(sethu_engine VERSION 0.3.0 LANGUAGES CXX)

find_package(OpenSSL REQUIRED COMPONENTS Crypto)
find_path(CURL_HEADERS curl/curl.h
    HINTS "${PROJECT_SOURCE_DIR}/../var/curl/usr/include/${CMAKE_LIBRARY_ARCHITECTURE}" REQUIRED)
find_library(CURL_RUNTIME NAMES curl libcurl.so.4 REQUIRED)
add_executable(sethu-engine src/main.cpp src/fetch.cpp)
target_include_directories(sethu-engine PRIVATE "${CURL_HEADERS}")
target_link_libraries(sethu-engine PRIVATE "${CURL_RUNTIME}" OpenSSL::Crypto)
target_compile_features(sethu-engine PRIVATE cxx_std_20)
set_target_properties(sethu-engine PROPERTIES CXX_EXTENSIONS OFF)
target_compile_definitions(sethu-engine PRIVATE SETHU_VERSION="${PROJECT_VERSION}")

if(MSVC)
    target_compile_options(sethu-engine PRIVATE /W4 /permissive-)
elseif(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    target_compile_options(sethu-engine PRIVATE -Wall -Wextra -Wpedantic -Wconversion -Wshadow)
endif()

include(CTest)
if(BUILD_TESTING)
    find_package(Python3 3.9 REQUIRED COMPONENTS Interpreter)
    add_test(
        NAME engine.cli
        COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/cli_contract.py"
                "$<TARGET_FILE:sethu-engine>" "${PROJECT_VERSION}" -v
    )
    set_tests_properties(engine.cli PROPERTIES TIMEOUT 30)
    add_test(NAME engine.transfer
        COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/transfer.py"
                "$<TARGET_FILE:sethu-engine>" -v)
    set_tests_properties(engine.transfer PROPERTIES TIMEOUT 60)
endif()
