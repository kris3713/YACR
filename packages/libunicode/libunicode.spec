%global         debug_package %nil

Name:           libunicode
Version:        0.9.5
Release:        1%{?dist}
Summary:        Modern C++20 Unicode Library

License:        Apache-2.0
URL:            https://github.com/contour-terminal/%{name}

Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz

BuildRequires:  gcc-c++
BuildRequires:  cmake
BuildRequires:  cmake(fmt)
BuildRequires:  cmake(range-v3)
BuildRequires:  unicode-ucd
BuildRequires:  pkgconfig(catch2)

%description
The goal of libunicode library is to bring painless unicode support to C++
with simple and easy to understand APIs. The API naming conventions are chosen
to look familiar to those using the C++ standard libary.


%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    devel
The %{name}-devel package contains development files for %{name}.

%package        tools
Summary:        Tools for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    tools
The %{name}-tools package contains tools about %{name}.


%prep
%autosetup -n ./%{name}-%{version}


%build
%cmake \
    -DCMAKE_BUILD_TYPE=Release \
    -DLIBUNICODE_UCD_DIR=/usr/share/unicode/ucd
%cmake_build


%install
%cmake_install


%files
%license LICENSE
%doc README.md
%{_libdir}/libunicode*.so.0*

%files devel
%{_includedir}/libunicode/
%{_libdir}/cmake/libunicode/
%{_libdir}/libunicode*.so

%files tools
%{_bindir}/unicode-query


%changelog
%autochangelog
