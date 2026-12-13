cmake_minimum_required(VERSION 3.20)
project(LearnSpectrum LANGUAGES CXX)
find_package(VTK REQUIRED COMPONENTS kissfft)
add_executable(spectrum spectrum.cxx)
target_compile_features(spectrum PRIVATE cxx_std_17)
target_link_libraries(spectrum PRIVATE VTK::kissfft)
set_target_properties(spectrum PROPERTIES SUFFIX ".mjs")
target_link_options(spectrum PRIVATE --no-entry -O3
  "-sEXPORTED_FUNCTIONS=['_filterStripes','_malloc','_free']"
  "-sEXPORTED_RUNTIME_METHODS=['HEAPU8','HEAPF64']"
  -sMODULARIZE=1 -sEXPORT_ES6=1 -sENVIRONMENT=web -sALLOW_MEMORY_GROWTH=1
  -sFILESYSTEM=0)
