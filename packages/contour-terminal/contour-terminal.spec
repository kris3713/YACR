%global         head_name %%(echo %name | cut '-d-' -f1)
%global         debug_package %nil

Name:           contour-terminal
Version:        0.8.0.9335
Release:        1%{?dist}
Summary:        Modern C++ Terminal Emulator

License:        Apache-2.0
URL:            http://%{name}.org/

Source:         https://github.com/%{name}/%{head_name}/archive/refs/tags/v%{version}.tar.gz

%if "%{fedora}" == "45"
BuildRequires:  openssl3-devel
%else
BuildRequires:  openssl-devel
%endif

BuildRequires:  gcc-c++
BuildRequires:  cmake
BuildRequires:  extra-cmake-modules
BuildRequires:  fmt-devel
BuildRequires:  guidelines-support-library-devel
BuildRequires:  range-v3-devel
BuildRequires:  yaml-cpp-devel
BuildRequires:  libxcb-devel
BuildRequires:  fontconfig-devel
BuildRequires:  freetype-devel
BuildRequires:  harfbuzz-devel
BuildRequires:  libxkbcommon-devel
BuildRequires:  libutempter-devel
BuildRequires:  pkgconfig(libssh2)

BuildRequires:  libunicode-devel
BuildRequires:  cmake(boxed-cpp)
BuildRequires:  cmake(reflection-cpp)

# provides tic
BuildRequires:  ncurses

BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib

BuildRequires:  catch-devel

BuildRequires:  cmake(Qt6Core)
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6Qml)
BuildRequires:  cmake(Qt6Quick)
BuildRequires:  cmake(Qt6QuickControls2)
BuildRequires:  cmake(Qt6Network)
BuildRequires:  cmake(Qt6Multimedia)
BuildRequires:  cmake(Qt6Widgets)
BuildRequires:  cmake(Qt6OpenGL)
BuildRequires:  cmake(Qt6OpenGLWidgets)
BuildRequires:  cmake(Qt6Core5Compat)
BuildRequires:  cmake(Qt6WaylandClient)
BuildRequires:  cmake(Qt6CorePrivate)
BuildRequires:  cmake(Qt6WaylandClientPrivate)
BuildRequires:  cmake(Qt6ShaderTools)
BuildRequires:  wayland-devel

Requires:       qt6-qt5compat kf6-filesystem ncurses-term

%description
Contour is a modern and actually fast, modal, virtual terminal emulator,
for everyday use. It is aiming for power users with a modern feature mindset.


%prep
%autosetup -n ./%{head_name}-%{version}


%build
%cmake \
  -DCMAKE_BUILD_TYPE=Release \
  -DCONTOUR_TESTING=ON \
  -DCONTOUR_USE_CPM=OFF
%cmake_build


%install
%cmake_install


%files
%{_bindir}/%{head_name}
%{_datadir}/applications/*.desktop
%{_datadir}/kio/servicemenus/*.desktop
%{_datadir}/%{head_name}/shell-integration/*
%{_iconsdir}/hicolor/*/apps/*.png
%{_metainfodir}/*.xml
/usr/lib/systemd/user/*
%exclude %{_datadir}/%{head_name}
# already included in ncurses-term package
%exclude %{_datadir}/terminfo/c/%{head_name}
%license ./LICENSE.txt ./vendor/core-cpp/NOTICE
%doc ./{README,SECURITY}.md


%changelog
%autochangelog
