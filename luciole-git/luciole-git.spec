%global commit          1a7032aeb92eb0ea888326a8dac8c7ca4b32a839
%global shortcommit     %(c=%{commit}; echo ${c:0:7})
%global upstreamname    luciole
%global upstreamrepo    pollen
%global upstreamurl     https://github.com/noctalia-dev/%{upstreamrepo}/tree/main/%{upstreamname}

Name:           luciole-git
Version:	1.3.0^9.%{shortcommit}
Release:	1%{?dist}
Summary:        Native Wayland file manager with fast previews, tabs and split view

License:        MIT
URL:            %{upstreamurl}
Source0:        https://github.com/noctalia-dev/%{upstreamrepo}/archive/%{commit}/%{upstreamrepo}-%{commit}.tar.gz

ExcludeArch:    %{ix86}

BuildRequires:  gcc-c++
BuildRequires:  meson >= 1.1
BuildRequires:  ninja-build
BuildRequires:  desktop-file-utils
BuildRequires:  pkgconf-pkg-config
BuildRequires:  wayland-devel
BuildRequires:  wayland-protocols-devel >= 1.49
BuildRequires:  libacl-devel
BuildRequires:  libarchive-devel
BuildRequires:  xz-devel
BuildRequires:  libpng-devel
BuildRequires:  librsvg2-devel
BuildRequires:  tomlplusplus-devel >= 3.4
BuildRequires:  json-devel
BuildRequires:  stb_image_resize2-devel
BuildRequires:  stb_image_write-devel
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-egl)
BuildRequires:  pkgconfig(wayland-cursor)
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(glesv2)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(cairo)
BuildRequires:  pkgconfig(cairo-ft)
BuildRequires:  pkgconfig(pango) >= 1.50
BuildRequires:  pkgconfig(pangocairo)
BuildRequires:  pkgconfig(pangoft2)
BuildRequires:  pkgconfig(harfbuzz)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(glib-2.0) >= 2.76
BuildRequires:  pkgconfig(gio-2.0) >= 2.76
BuildRequires:  pkgconfig(gio-unix-2.0) >= 2.76
BuildRequires:  pkgconfig(gdk-pixbuf-2.0) >= 2.44
BuildRequires:  pkgconfig(tomlplusplus) >= 3.4
BuildRequires:  pkgconfig(nlohmann_json)
BuildRequires:  pkgconfig(libarchive)
BuildRequires:  pkgconfig(liblzma)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(librsvg-2.0)
BuildRequires:  pkgconfig(libcurl)
BuildRequires:  pkgconfig(libxml-2.0)
BuildRequires:  pkgconfig(libwebp)
BuildRequires:  pkgconfig(libwebpdemux)
BuildRequires:  pkgconfig(libjxl) >= 0.9
BuildRequires:  pkgconfig(libjxl_threads)
BuildRequires:  pkgconfig(lcms2)

Requires:       pollen-toolkit = %{version}-%{release}
Requires:       gvfs
Requires:       udisks2
Requires:       glib-networking
Requires:       shared-mime-info
Requires:       gsettings-desktop-schemas
Requires:       dconf

Recommends:     adwaita-icon-theme
Recommends:     hicolor-icon-theme
Recommends:     glycin-loaders
Recommends:     bubblewrap
Recommends:     libheif
Recommends:     (ffmpeg-free or ffmpeg)
Recommends:     ffmpegthumbnailer
Recommends:     poppler-utils
Recommends:     7zip
Recommends:     gvfs-afc
Recommends:     gvfs-mtp
Recommends:     gvfs-smb
Recommends:     xdg-terminal-exec
Recommends:     xdg-desktop-portal

Conflicts:      %{upstreamname}
# Terra
Conflicts:      %{upstreamname}-nightly

%description
Luciole, a native Wayland file manager using the Pollen toolkit.

%package -n pollen-toolkit-git
Summary:        Shared graphics and UI toolkit for Pollen applications
Provides:       pollen-toolkit = %{version}-%{release}

%description -n pollen-toolkit-git
The shared graphics, rendering, text, Wayland and UI toolkit used by Luciole
and other Pollen applications. This package is built from the same Pollen
revision as luciole-git.

%prep
%autosetup -n %{upstreamrepo}-%{commit}

%build
%meson \
    --buildtype=release \
    -Db_ndebug=true \
    -Dauto_features=disabled \
    -Dluciole=enabled \
    -Dtests=disabled
%meson_build

%install
%meson_install --tags luciole,pollen-toolkit

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/dev.noctalia.%{upstreamname}.desktop
desktop-file-validate %{buildroot}%{_datadir}/applications/dev.noctalia.%{upstreamname}-chooser.desktop

%files
%doc README.md PACKAGING.md
%license LICENSE
%license %{_datadir}/licenses/%{upstreamname}/LICENSE
%{_bindir}/%{upstreamname}
%{_datadir}/applications/dev.noctalia.%{upstreamname}.desktop
%{_datadir}/applications/dev.noctalia.%{upstreamname}-chooser.desktop
%{_datadir}/bash-completion/completions/%{upstreamname}
%{_datadir}/dbus-1/services/dev.noctalia.%{upstreamname}.FileManager1.service
%{_datadir}/dbus-1/services/org.freedesktop.impl.portal.desktop.%{upstreamname}.service
%{_datadir}/fish/vendor_completions.d/%{upstreamname}.fish
%{_datadir}/icons/hicolor/scalable/apps/dev.noctalia.%{upstreamname}.svg
%{_datadir}/%{upstreamname}/assets/translations/
%{_datadir}/xdg-desktop-portal/portals/%{upstreamname}.portal
%{_datadir}/zsh/site-functions/_%{upstreamname}

%files -n pollen-toolkit-git
%license LICENSE
%{_libdir}/pollen/libpollen-toolkit.so
%{_datadir}/pollen-toolkit/

%changelog
%autochangelog
