idf_component_register(SRC_DIRS "." REQUIRES yari)

target_compile_options(${COMPONENT_LIB} PRIVATE -O3 -ffast-math -fno-math-errno)
