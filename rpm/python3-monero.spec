# The rpm package of the module, the same as the deb package of debian/ for Fedora and the Enterprise Linux. It is built by rpm/build.sh in a
# container, in place, on the working tree and its submodules, and it needs the network (the static expat and unbound, scikit-build-core): it is
# a package of the releases of this project and not one for the repositories of a distribution.

# the version is declared in pyproject.toml only, rpm/build.sh reads it from there
%if "%{?pkg_version}" == ""
%{error:pkg_version is not defined, build with rpm/build.sh}
%endif

# no package of debug symbols, as the deb package has none. The module is stripped by pybind11
%global debug_package %{nil}

Name:           python3-monero
Version:        %{pkg_version}
Release:        1%{?dist}
Summary:        Python bindings for monero-cpp
License:        MIT
URL:            https://github.com/libmonero/monero-python
# the 32 bit architectures are not built
ExclusiveArch:  x86_64 aarch64

# the toolchain, which a build root of rpm does not have
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  cmake
BuildRequires:  git
BuildRequires:  ccache
# what bin/install_static_deps.sh downloads and builds
BuildRequires:  wget
BuildRequires:  bzip2
BuildRequires:  tar
BuildRequires:  gzip
BuildRequires:  findutils
BuildRequires:  autoconf
BuildRequires:  libtool
BuildRequires:  bison
BuildRequires:  flex
BuildRequires:  gperf
# the Build-Depends of debian/control
BuildRequires:  boost-devel
BuildRequires:  boost-static
BuildRequires:  hidapi-devel
BuildRequires:  libevent-devel
BuildRequires:  libsodium-devel
# monero is built with STATIC=ON and looks for libsodium.a, which the debian package has in -dev and Fedora has in its own package
BuildRequires:  libsodium-static
BuildRequires:  libunwind-devel
BuildRequires:  libusb1-devel
BuildRequires:  libzstd-devel
BuildRequires:  nettle-devel
BuildRequires:  openpgm-devel
# Fedora 45 has OpenSSL 4, which monero does not build with (contrib/epee/src/net_ssl.cpp keeps the const X509_NAME* that
# X509_get_subject_name() returns in a pointer that is not const). Its package of OpenSSL 3 takes the place of openssl-devel
%if 0%{?fedora} >= 45
BuildRequires:  openssl3-devel
%else
BuildRequires:  openssl-devel
%endif
BuildRequires:  pkgconfig
BuildRequires:  protobuf-compiler
BuildRequires:  protobuf-devel
BuildRequires:  python3-devel
BuildRequires:  python3-pip
BuildRequires:  pybind11-devel
BuildRequires:  readline-devel
BuildRequires:  systemd-devel
BuildRequires:  unbound-devel
BuildRequires:  xz-devel
BuildRequires:  zeromq-devel

%description
This package provides Python 3 bindings for the monero-cpp library using pybind11.

%prep
# nothing: rpmbuild --build-in-place builds the tree that rpm/build.sh is run on

%build
# monero and the module set their own flags, the same on every distribution (bin/hardening_flags.sh and CMakeLists.txt), and the ones that
# rpm exports, with LTO and annobin, are not the ones that the checks of the hardening were written for
unset CFLAGS CPPFLAGS CXXFLAGS FFLAGS FCFLAGS LDFLAGS RUSTFLAGS LT_SYS_LIBRARY_PATH

# KEEP_CCACHE_STATS in the environment keeps the statistics of ccache as they are: CI builds monero-project and monero-cpp in steps of its
# own before, and shows the statistics of all of them
[ -n "${KEEP_CCACHE_STATS:-}" ] || ccache --zero-stats || :
JOBS=%{_smp_build_ncpus} sh bin/install_static_deps.sh

# scikit-build-core of pyproject.toml, which is not in every release, in a directory of its own, at the version of requirements-build.txt that CI
# builds with too. There are no hashes: pip would need them for the dependencies of scikit-build-core too
skbuild_core=$(sed -n 's/^\(scikit-build-core==[0-9][0-9.]*\).*/\1/p' requirements-build.txt)
[ -n "$skbuild_core" ] || { echo "scikit-build-core has no version in requirements-build.txt" >&2; exit 1; }
%{python3} -m pip install --quiet --target %{_builddir}/scikit-build-core "$skbuild_core"

JOBS=%{_smp_build_ncpus} bin/build_monero_cpp.sh

%install
unset CFLAGS CPPFLAGS CXXFLAGS FFLAGS FCFLAGS LDFLAGS RUSTFLAGS LT_SYS_LIBRARY_PATH

# ENABLE_LTO=OFF in the environment builds the module without link-time optimization (CMakeLists.txt). CI sets it for the packages of main and
# of the pull requests, which are snapshots that nobody installs from a release, to make the link short, and not for the ones of a release.
# With it, and with more than one job, cmake sets the flags of LTO instead of pybind11, so that the link of the module runs LTO in parallel, on
# all the cpus (cmake 3.24 and later, the ones of every distribution built here). With one job it stays serial, which needs less memory
if [ "${ENABLE_LTO:-}" = OFF ]; then
    export CMAKE_ARGS=-DENABLE_LTO=OFF
elif [ %{_smp_build_ncpus} -gt 1 ]; then
    export CMAKE_ARGS=-DCMAKE_INTERPROCEDURAL_OPTIMIZATION=ON
fi

# BINDINGS_O1=ON in the environment compiles the module with -O1 (CMakeLists.txt). CI sets it for the packages of main and of the pull
# requests, which are snapshots that nobody installs from a release, and not for the ones of a release: a build with no variable has -O3
if [ "${BINDINGS_O1:-}" = ON ]; then
    export CMAKE_ARGS="${CMAKE_ARGS:+$CMAKE_ARGS }-DBINDINGS_O1=ON"
fi

# the module is built here by scikit-build-core, which finds what %%build built
PYTHONPATH=%{_builddir}/scikit-build-core CMAKE_BUILD_PARALLEL_LEVEL=%{_smp_build_ncpus} \
    %{python3} -m pip install -vvv . --no-build-isolation --no-deps --target %{buildroot}%{python3_sitearch}
rm -rf %{buildroot}%{python3_sitearch}/pybind11* %{buildroot}%{python3_sitearch}/bin
ccache --show-stats || :

%files
%license LICENSE
%doc README.md
%{python3_sitearch}/monero*

%changelog
* %(date +"%a %b %d %Y") everoddandeven <everoddandeven@protonmail.com> - %{version}-%{release}
- Build of %{version}
