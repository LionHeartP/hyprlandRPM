Name:           hypriv
Version:        0.1.0
Release:        %autorelease -b2
Summary:        A simple image viewer for Wayland compositors

License:        BSD-3-Clause
URL:            https://github.com/hyprwm/hypriv
Source0:        %{url}/archive/v%{version}/%{name}-v%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  ninja-build
BuildRequires:  pkgconf-pkg-config
BuildRequires:  desktop-file-utils

# Match the version constraints and libraries in the upstream CMakeLists.txt.
BuildRequires:  pkgconfig(cairo)
BuildRequires:  pkgconfig(exiv2)
BuildRequires:  pkgconfig(hyprtoolkit) >= 0.8.0
BuildRequires:  pkgconfig(hyprutils) >= 0.14.5
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(xkbcommon)

%description
A simple image viewer for Wayland compositors written in hyprtoolkit. It
supports zooming, panning, browsing images in a directory, and viewing image
metadata including EXIF, IPTC, and XMP.

%prep
%autosetup -n %{name}-%{version}

%build
%cmake -GNinja \
    -DCMAKE_INSTALL_PREFIX=%{_prefix} \
    -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_TESTING=OFF
%cmake_build

%check
desktop-file-validate contrib/hypriv.desktop

%install
%cmake_install

%files
%license LICENSE
%doc README.md
%{_bindir}/hypriv
%{_datadir}/applications/hypriv.desktop

%changelog
%autochangelog
