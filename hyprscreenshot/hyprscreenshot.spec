Name:           hyprscreenshot
Version:        0.1.0
Release:        %autorelease
Summary:        A hyprtoolkit-based screenshot utility

License:        BSD-3-Clause
URL:            https://github.com/hyprwm/hyprscreenshot
Source0:        https://github.com/hyprwm/hyprscreenshot/archive/v%{version}/%{name}-v%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  ninja-build
BuildRequires:  pkgconf-pkg-config
BuildRequires:  desktop-file-utils

BuildRequires:  pkgconfig(hyprtoolkit) >= 0.8.0
BuildRequires:  pkgconfig(hyprutils) >= 0.14.3
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(cairo)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(libpng)

# OCR is optional. The program can use the tesseract command-line tool when libtesseract is unavailable.
Suggests:       tesseract

%description
A simple screenshot utility for Wayland compositors written in hyprtoolkit

%prep
%autosetup -n %{name}-%{version}

%build
%cmake -GNinja \
    -DCMAKE_INSTALL_PREFIX=%{_prefix} \
    -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_TESTING=OFF

%cmake_build

%check
desktop-file-validate contrib/hyprscreenshot.desktop

%install
%cmake_install

%files
%license LICENSE
%doc README.md
%{_bindir}/hyprscreenshot
%{_datadir}/applications/hyprscreenshot.desktop

%changelog
%autochangelog
