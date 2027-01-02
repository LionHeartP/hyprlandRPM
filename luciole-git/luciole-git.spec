%global commit          4c7e2ca090039f4bcfbab6a5a444e147ac7e163a
%global shortcommit     %(echo %{commit} | cut -c1-7)
%global upstreamname    luciole
%global upstreamrepo    pollen
%global upstreamurl     https://github.com/noctalia-dev/%{upstreamrepo}/tree/main/%{upstreamname}

Name:           luciole-git
Version:	1.3.0^10.%{shortcommit}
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
BuildRequires:  pkgconfig(libacl)
BuildRequires:  pkgconfig(tomlplusplus) >= 3.4
BuildRequires:  pkgconfig(nlohmann_json)
BuildRequires:  pkgconfig(libarchive)
BuildRequires:  pkgconfig(liblzma)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(librsvg-2.0)
BuildRequires:  pkgconfig(libcurl) >= 7.85
BuildRequires:  pkgconfig(libxml-2.0) >= 2.9
BuildRequires:  pkgconfig(libwebp)
BuildRequires:  pkgconfig(libwebpdemux)
BuildRequires:  pkgconfig(libjxl) >= 0.9
BuildRequires:  pkgconfig(libjxl_threads)
BuildRequires:  pkgconfig(lcms2)

Provides:       bundled(wuffs) = 0.4.0~alpha.13

Requires:       gvfs
Requires:       udisks2
Requires:       glib-networking
Requires:       shared-mime-info
Requires:       gsettings-desktop-schemas
Requires:       dconf

Recommends:     adwaita-icon-theme
Recommends:     hicolor-icon-theme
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

%prep
%autosetup -n %{upstreamrepo}-%{commit}

# Keep Luciole's matching library and fonts private to this build.
sed -i -e "s|get_option('libdir') / 'pollen'|get_option('libdir') / 'luciole'|" \
       -e "s|shared_library('pollen-toolkit',|shared_library('luciole-pollen-toolkit',|" \
       -e "s|get_option('datadir') / 'pollen-toolkit'|get_option('datadir') / 'luciole/toolkit'|" toolkit/meson.build
sed -i 's|installedDataRoot() / "pollen-toolkit"|installedDataRoot() / "luciole/toolkit"|' toolkit/core/files/resource_paths.cpp
sed -i "s/fallback: 'unknown'/fallback: '%{shortcommit}'/" luciole/meson.build
grep -Fq 'installedDataRoot() / "luciole/toolkit"' toolkit/core/files/resource_paths.cpp

%build
%meson \
    --buildtype=release \
    -Db_ndebug=true \
    -Dauto_features=disabled \
    -Dluciole=enabled \
    -Dtests=disabled
%meson_build

%install
%meson_install

%check
test -s %{buildroot}%{_libdir}/luciole/libluciole-pollen-toolkit.so
test -s %{buildroot}%{_datadir}/luciole/toolkit/fonts/pollen-tabler.ttf
test -s %{buildroot}%{_datadir}/luciole/toolkit/fonts/pollen-tabler.json
desktop-file-validate %{buildroot}%{_datadir}/applications/dev.noctalia.%{upstreamname}.desktop
desktop-file-validate %{buildroot}%{_datadir}/applications/dev.noctalia.%{upstreamname}-chooser.desktop

%files
%doc luciole/README.md
%license LICENSE third_party/wuffs/LICENSE-MIT
%license %{_datadir}/licenses/%{upstreamname}/LICENSE
%{_bindir}/%{upstreamname}
%{_datadir}/applications/dev.noctalia.%{upstreamname}.desktop
%{_datadir}/applications/dev.noctalia.%{upstreamname}-chooser.desktop
%{_datadir}/bash-completion/completions/%{upstreamname}
%{_datadir}/dbus-1/services/dev.noctalia.%{upstreamname}.FileManager1.service
%{_datadir}/dbus-1/services/org.freedesktop.impl.portal.desktop.%{upstreamname}.service
%{_datadir}/fish/vendor_completions.d/%{upstreamname}.fish
%{_datadir}/icons/hicolor/scalable/apps/dev.noctalia.%{upstreamname}.svg
%{_libdir}/luciole/
%dir %{_datadir}/luciole
%{_datadir}/luciole/assets/
%dir %{_datadir}/luciole/toolkit
%dir %{_datadir}/luciole/toolkit/fonts
%license %{_datadir}/luciole/toolkit/fonts/tabler-icons-license.txt
%{_datadir}/luciole/toolkit/fonts/pollen-tabler.ttf
%{_datadir}/luciole/toolkit/fonts/pollen-tabler.json
%{_datadir}/xdg-desktop-portal/portals/%{upstreamname}.portal
%{_datadir}/zsh/site-functions/_%{upstreamname}

%changelog
%autochangelog
