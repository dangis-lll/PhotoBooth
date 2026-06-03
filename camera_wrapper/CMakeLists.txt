cmake_minimum_required(VERSION 3.10)
project(CameraWrapper LANGUAGES CXX)

set(_src_dir ${CMAKE_CURRENT_SOURCE_DIR}/app)
set(_hdr_dir ${CMAKE_CURRENT_SOURCE_DIR}/app/CRSDK)
set(_lib_dir ${CMAKE_CURRENT_SOURCE_DIR}/external/crsdk)

find_package(Threads REQUIRED)

add_executable(wrapper
    wrapper.cpp
    ${_src_dir}/httplib.h
    ${_hdr_dir}/CameraRemote_SDK.h
    ${_hdr_dir}/CrCommandData.h
    ${_hdr_dir}/CrControlCode.h
    ${_hdr_dir}/CrDefines.h
    ${_hdr_dir}/CrDeviceProperty.h
    ${_hdr_dir}/CrError.h
    ${_hdr_dir}/CrImageDataBlock.h
    ${_hdr_dir}/CrOperationCode.h
    ${_hdr_dir}/CrTypes.h
    ${_hdr_dir}/ICrCameraObjectInfo.h
    ${_hdr_dir}/IDeviceCallback.h
)

target_include_directories(wrapper PRIVATE ${_src_dir} ${_hdr_dir})

find_library(_cr_core Cr_Core HINTS ${_lib_dir})
target_link_libraries(wrapper PRIVATE ${_cr_core})

if(UNIX AND NOT APPLE)
    target_link_libraries(wrapper PRIVATE Threads::Threads)
endif()

set_target_properties(wrapper PROPERTIES
    CXX_STANDARD 17
    CXX_STANDARD_REQUIRED YES
    CXX_EXTENSIONS NO
    BUILD_RPATH "$ORIGIN"
    INSTALL_RPATH "$ORIGIN"
)

if(APPLE)
    set_target_properties(wrapper PROPERTIES
        BUILD_RPATH "@executable_path"
    )
endif()

# Copy DLLs to output directory
if(WIN32)
    add_custom_command(TARGET wrapper POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E copy_directory ${_lib_dir} $<TARGET_FILE_DIR:wrapper>
    )
elseif(UNIX AND NOT APPLE)
    add_custom_command(TARGET wrapper POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E copy_directory ${_lib_dir} $<TARGET_FILE_DIR:wrapper>
    )
endif()
