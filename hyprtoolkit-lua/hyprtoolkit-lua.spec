Name:           hyprtoolkit-lua
Version:        0.1.0
Release:        %autorelease -b2
Summary:        Lua 5.5 bindings for Hyprtoolkit

License:        BSD-3-Clause
URL:            https://github.com/hyprwm/hyprtoolkit-lua
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cmake >= 4.3
BuildRequires:  gcc-c++
BuildRequires:  ninja-build
BuildRequires:  pkgconfig(hyprtoolkit)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  lua-devel

Requires:       hyprtoolkit
Requires:       lua-libs

%description
%{summary}. Provides a native Lua module and script runner
for developing GUI applications using Hyprtoolkit.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       hyprtoolkit-devel
Requires:       lua-devel

%description    devel
Development headers and pkg-config files for %{name}.

%prep
%autosetup

# Fedora uses lua.pc / pkgconfig(lua), not lua5.5.pc
sed -i 's/Requires: hyprtoolkit, lua5\.5/Requires: hyprtoolkit, lua/' hyprtoolkit-lua.pc.in

%if 0%{?fedora} == 44
%global build_tests OFF
%global lua_cmod_dir %{_libdir}/lua/5.4

# Fedora 44 ships Lua 5.4
sed -i 's/find_package(Lua 5.5 EXACT REQUIRED)/find_package(Lua 5.4 EXACT REQUIRED)/' CMakeLists.txt

%else
%global build_tests ON
%global lua_cmod_dir %{_libdir}/lua/5.5
%endif

%build
%cmake -GNinja \
    -DCMAKE_BUILD_TYPE=Release \
	-DBUILD_TESTING:BOOL=%{build_tests} \
    -DHYPRTOOLKIT_LUA_ENABLE_GUI_TESTS=OFF \
    -DHYPRTOOLKIT_LUA_ENABLE_EMBEDDED_TESTS=OFF \
	-DHYPRTOOLKIT_LUA_INSTALL_CMOD_DIR=%{lua_cmod_dir}
%cmake_build

%install
%cmake_install

%check
%ctest

%files
%license LICENSE
%doc README.md
%{_bindir}/hyprtoolkit-lua
%{_libdir}/libhyprtoolkit-lua.so.0
%{_libdir}/libhyprtoolkit-lua.so.0.1.0
%{lua_cmod_dir}/hyprtoolkit.so

%files devel
%{_includedir}/hyprtoolkit-lua/
%{_libdir}/libhyprtoolkit-lua.so
%{_libdir}/pkgconfig/hyprtoolkit-lua.pc

%changelog
%autochangelog
