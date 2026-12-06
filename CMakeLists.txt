cmake_minimum_required(VERSION 3.16)

# The yari engine ships with the yari CLI, which sets YARI_HOME: build with `yari build esp32`.
if(NOT DEFINED ENV{YARI_HOME})
    message(FATAL_ERROR "YARI_HOME is not set: build with `yari build esp32`")
endif()
set(EXTRA_COMPONENT_DIRS $ENV{YARI_HOME}/src/yari)

include($ENV{IDF_PATH}/tools/cmake/project.cmake)
idf_build_set_property(MINIMAL_BUILD ON)
idf_build_set_property(COMPILE_OPTIONS "-DYR_MULTITHREAD" APPEND)
project(anubi)
