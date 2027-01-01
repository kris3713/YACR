%global         __brp_check_rpaths %nil
# The reason for this is to avoid the "broken rpath" error

%global         __provides_exclude_from ^/opt/%{app_name}/.*$
%global         __requires_exclude_from ^/opt/%{app_name}/.*$
%global         app_name %%(v='%{name}'; echo "${v^}")
%global         app_id com.zarz.%{name}
%global         debug_package %nil

%ifarch x86_64
%global         build_target x64
%else
%global         build_target arm64
%endif

Name:           mornye
Version:        5.6.7
Release:        1%{?dist}
Summary:        Play, organize and download your music library

License:        LGPL-3.0-only
URL:            https://github.com/mornyeapp/%{app_name}

Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz

BuildRequires:  mise
BuildRequires:  git jq which
BuildRequires:  rustup openssl-devel gcc-c++ cmake clang-devel
BuildRequires:  ninja-build glib2-devel gtk3-devel mpv-devel
BuildRequires:  libgcc gstreamer1-plugins-base-devel
BuildRequires:  alsa-lib-devel xz-devel glibc-devel
BuildRequires:  libsecret-devel java-25-openjdk-devel
BuildRequires:  p11-kit-devel
BuildRequires:  (ffmpeg-devel or ffmpeg-free-devel)
Requires:       glib2 gtk3 mpv-libs libsecret libgcc xz
Requires:       gstreamer1 gstreamer1-plugins-base alsa-lib

ExclusiveArch:  x86_64

%description
Mornye is an extension-driven music player and library manager. It plays
local and network music, edits metadata, and fetches tracks and lyrics
through extensions you install.

%prep
%autosetup -n ./%{app_name}-%{version}
git init -q
git remote add origin '%{url}.git' > /dev/null
git fetch --tags --depth=1 2> /dev/null
git checkout -fb 'v%{version}' 'v%{version}'

%build
# Rust backend library (loads via dart:ffi from the bundle). The pinned
# toolchain in rust_backend/rust-toolchain.toml is installed on first use.
export RUSTUP_HOME="$PWD/.rustup"
export CARGO_HOME="$PWD/.cargo"
rustup-init -y --no-modify-path \
  --default-toolchain stable
export PATH="$PATH:$CARGO_HOME/bin"
bash -x ./scripts/build_rust_backend.sh desktop

# bash -x ./scripts/fetch_desktop_ffmpeg.sh linux-%%{build_target}
# export PATH="$PATH:$(realpath ./build/ffmpeg/%%{build_target})"

# Install flutter with mise
export MISE_GLOBAL_CONFIG_FILE=''
export MISE_CACHE_DIR="$PWD/.mise_cache"
export MISE_DATA_DIR="$PWD/.mise_data"
export PUB_CACHE="$PWD/.pub-cache"
flutter_version="$(jq -r '.flutter' ./.fvmrc)"
mise install "vfox:jdx/vfox-flutter@$flutter_version"
export PATH="$PATH:$(mise where "vfox:jdx/vfox-flutter@$flutter_version")/bin"

# Build app
export FLUTTER_PREBUILT_ENGINE_VERSION="$(cat ./patches/flutter/*-desktop-engine.version)"
REAL_DIR="$(dirname "$(readlink -f "$(command -v javac)")")"
export JAVA_HOME="$(dirname "$REAL_DIR")"
unset CFLAGS CXXFLAGS LDFLAGS
flutter --no-version-check pub get
dart ./scripts/gen_l10n.dart
dart ./scripts/prepare_flutter_sdk.dart
flutter --no-version-check build linux --release -v \
  --target ./lib/main.dart \
  --dart-define="GIT_COMMIT=$(git rev-parse --short=8 HEAD)"


%install
# Create the new build root
install -d %{buildroot}{%{_bindir},/opt/%{app_name}}

# Copy the application files to the application directory
cp -a ./build/linux/x64/release/bundle/* %{buildroot}/opt/%{app_name}

# Create a symlink to the application binary
ln -s /opt/%{app_name}/%{name} %{buildroot}%{_bindir}

# Install the application icons
LINUX_FILES='./linux/packaging'
install -Dm 0644 "$LINUX_FILES/icons/%{name}-256.png" \
  %{buildroot}%{_iconsdir}/hicolor/256x256/apps/%{app_id}.png
install -Dm 0644 "$LINUX_FILES/icons/%{name}-128.png" \
  %{buildroot}%{_iconsdir}/hicolor/128x128/apps/%{app_id}.png

# Install the desktop file
install -Dm 0644 "$LINUX_FILES/%{app_id}.desktop" \
  -t %{buildroot}%{_datadir}/applications

install -Dm 0644 "$LINUX_FILES/%{app_id}.metainfo.xml" \
  -t %{buildroot}%{_metainfodir}



%files
/opt/%{app_name}
%{_bindir}/%{name}
%{_datadir}/applications/%{app_id}.desktop
%{_iconsdir}/hicolor/*/apps/%{app_id}.png
%{_metainfodir}/%{app_id}.metainfo.xml
%license ./{LICENSE,COPYING}
%doc ./README.md


%changelog
%autochangelog
