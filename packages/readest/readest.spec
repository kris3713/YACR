%global         __provides_exclude_from ^/opt/%{app_name}/.*$
%global         __requires_exclude_from ^/opt/%{app_name}/.*$
%global         git_url https://github.com/%{name}/%{name}
%global         app_name %%(v="%{name}"; echo "${v^}")
%global         debug_package %nil

%ifarch x86_64
%global         build_target x86_64-unknown-linux-gnu
%else
%global         build_target aarch64-unknown-linux-gnu
%endif

Name:           readest
Version:        0.12.26
Release:        1%{?dist}
Summary:        A free, open-source EPUB and PDF reader designed for deep, immersive reading

License:        LGPL-3.0-or-later AND GPL-3.0-only
URL:            https://%{name}.com/

Source0:        %{git_url}/archive/refs/tags/v%{version}.tar.gz
Source1:        %{app_name}.desktop

BuildRequires:  nodejs nodejs-npm rustup gcc-c++ openssl-devel libsoup3-devel
BuildRequires:  javascriptcoregtk4.1-devel webkit2gtk4.1-devel alsa-lib-devel
BuildRequires:  gtk3-devel libayatana-appindicator-gtk3-devel libxdo-devel
BuildRequires:  git mise clang-devel

# To avoid having syslog-ng as a dependency; required
# libraries (shared objects) will need to be manually listed.
Requires:       openssl-libs glib2 gtk3 gdk-pixbuf2 libgcc systemd-libs
Requires:       zlib-ng-compat libffi pango cairo harfbuzz fontconfig
Requires:       fribidi atk libepoxy libXi at-spi2-atk libcloudproviders
Requires:       libtinysparql libwayland-client libXfixes libxkbcommon
Requires:       libwayland-cursor libwayland-egl libXext libXcursor
Requires:       libXdamage libXcomposite libXrandr libXinerama
Requires:       glycin-libs libmount libselinux pcre2 libthai libpng
Requires:       freetype libXrender libxcb pixman graphite2 libxml2
Requires:       at-spi2-core json-glib sqlite-libs lcms2 libseccomp
Requires:       libblkid libdatrie libbrotli bzip2-libs libXau xz-libs

%description
%summary.
Enjoy highlights, notes, split-screen reading, text-to-speech, and cloud sync.


%prep
%autosetup -n ./%{name}-%{version}
git init -q
git remote add origin '%{git_url}.git' > /dev/null
git fetch --tags --depth=1 2> /dev/null
git checkout -fb 'v%{version}' 'v%{version}'
git submodule -q update --init --recursive


%build
# Setup mise, and install pnpm
export MISE_GLOBAL_CONFIG_FILE=''
export MISE_CACHE_DIR="$(realpath ./.mise_cache)"
export MISE_DATA_DIR="$(realpath ./.mise_data)"
mise install pnpm@latest
export PATH="$PATH:$(mise where pnpm@latest)"

export PNPM_CONFIG_STORE_DIR="$(realpath ./.pnpm-store)"
export PNPM_HOME="$(realpath ./.pnpm)"
export pnpm_config_cache_dir="$(realpath ./.pnpm_cache)"
export npm_config_cache="$(realpath ./.node_cache)"
export RUSTUP_HOME="$(realpath ./.rustup)"
export CARGO_HOME="$(realpath ./.cargo)"

# Install rustup to ensure latest rust toolchain
rustup-init -y --no-modify-path \
  --default-toolchain stable
export PATH="$PATH:$CARGO_HOME/bin"

# Turn off Nextjs telementry
# and pnpm's update notifier
export NEXT_TELEMETRY_DISABLED=1
export PNPM_CONFIG_UPDATE_NOTIFIER=false

env NODE_ENV='dev' pnpm install
pnpm --filter @readest/readest-app setup-vendors
# git submodule -q update --init --recursive # rerun this again

env NODE_ENV='production' pnpm tauri build \
  --no-bundle \
  --target %build_target \
  -- "-j$(nproc)"


%install
install -d %{buildroot}{/opt/%{app_name},%{_bindir}}

# Copy all the application files to the application dir
RELEASE_DIR='./target/%{build_target}/release'
cp -a "$RELEASE_DIR/build"/{*.so*,*.pak,locales,icudtl.dat,vk_swiftshader_icd.json} \
  %{buildroot}/opt/%{app_name}
cp -a "$RELEASE_DIR/build"/{chrome-sandbox,v8_context_snapshot.bin,CREDITS.html} \
  %{buildroot}/opt/%{app_name}
cp -a "$RELEASE_DIR/%{name}" \
  %{buildroot}/opt/%{app_name}

# Symlink the application binary
ln -sv /opt/%{app_name}/%{name} %{buildroot}%{_bindir}

# Install the desktop file
install -Dm 0644 %SOURCE1 \
  -t %{buildroot}%{_datadir}/applications

# For later use
STD_SIZES=('32x32' '128x128' '256x256' '512x512')
NSTD_SIZES=(
  '30x30' '44x44' '50x50' '89x89' '107x107'
  '142x142' '150x150' '284x284' '310x310'
)
ICONS_DIR='./apps/%{name}-app/src-tauri/icons'

# Reorganize icon names
mv -v "$ICONS_DIR/${STD_SIZES[1]}@2x.png" "$ICONS_DIR/${STD_SIZES[2]}.png"
mv -v "$ICONS_DIR/icon.png" "$ICONS_DIR/${STD_SIZES[3]}.png"
mv -v "$ICONS_DIR/StoreLogo.png" "$ICONS_DIR/Square${NSTD_SIZES[2]}Logo.png"

# install the application icons
for size in "${STD_SIZES[@]}"; do
  install -Dm 0644 "$ICONS_DIR/$size.png" \
    "%{buildroot}%{_iconsdir}/hicolor/$size/apps/%{name}.png"
done
for size in "${NSTD_SIZES[@]}"; do
  install -Dm 0644 "$ICONS_DIR/Square${size}Logo.png" \
    "%{buildroot}%{_iconsdir}/hicolor/$size/apps/%{name}.png"
done


%files
%{_bindir}/%{name}
/opt/%{app_name}
%{_datadir}/applications/%{app_name}.desktop
%{_iconsdir}/hicolor/*/apps/%{name}.png
%license ./LICENSE
%doc ./{README,SECURITY,CONTRIBUTING}.md


%changelog
%autochangelog
