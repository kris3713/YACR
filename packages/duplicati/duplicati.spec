# rpmbuild keeps adding this non-existant/useless requirement
%global         __requires_exclude liblttng-ust.*
%global         __requires_exclude libmscordaccore.*

%global         __provides_exclude_from ^%{_libdir}/.*$
%global         __spec_install_post %nil
%global         git_url https://github.com/%{name}/%{name}
%global         head_version %%(echo %real_version | cut '-d_' -f1)
%global         real_version 2.4.1.2_stable_2026-11-30
%global         app_id com.%{name}.app
%global         app_name %%(v='%{name}'; echo "${v^}")
%global         debug_package %nil

%ifarch x86_64
%global         rel_type linux-x64
%else
%global         rel_type linux-arm64
%endif

%global         common_desc %{expand:
Duplicati is a free, open-source backup client that securely stores
encrypted, incremental, and compressed backups on cloud storage services
and remote file servers. It supports targets like Amazon S3, Backblaze B2,
Microsoft OneDrive, WebDAV, SSH, FTP (and many more).
}

Name:           duplicati
Version:        %(echo %real_version | tr '-' '~')
Release:        1%{?dist}
Summary:        Store securely encrypted backups in the cloud, or on remote file servers

License:        MIT
URL:            https://%{name}.com/

Source0:        %{git_url}/archive/refs/tags/v%{version_no_tilde}.tar.gz
Source1:        %{name}-aescrypt
Source2:        %{name}-autotune-tool
Source3:        %{name}-autoupdater
Source4:        %{name}-backend-tester
Source5:        %{name}-backend-tool
Source6:        %{name}-cli
Source7:        %{name}-configure
Source8:        %{name}-database-tool
Source9:        %{name}-recovery-tool
Source10:       %{name}-secret-tool
Source11:       %{name}-server
Source12:       %{name}-server-util
Source13:       %{name}-service
Source14:       %{name}-snapshots
Source15:       %{name}-source-tool
Source16:       %{name}-sync-tool

BuildRequires:  systemd-rpm-macros
BuildRequires:  nodejs nodejs-npm git dotnet-sdk-10.0
Requires:       gtk-update-icon-cache systemd

Conflicts:      %{name}-cli = %version
Conflicts:      %{name}-agent = %version

%description %common_desc


%package        cli
Summary:        This is the cli-only package for %name
Requires:       systemd
Conflicts:      %name = %{version}-%{release}
Conflicts:      %{name}-agent = %{version}-%{release}

%description    cli %common_desc


%package        agent
Summary:        This is the agent-only package for %name
Requires:       systemd
Conflicts:      %name = %{version}-%{release}
Conflicts:      %{name}-cli = %{version}-%{release}

%description    agent %common_desc


%prep
%autosetup -n ./%{name}-%{version_no_tilde}
git init -q
git remote add origin '%{git_url}.git' > /dev/null
git fetch --tags --depth=1 2> /dev/null
git checkout -fb 'v%{version_no_tilde}' 'v%{version_no_tilde}'

%build
export NUGET_PACKAGES="$(realpath ./.nuget_cache)"
export DOTNET_NOLOGO=true
export DOTNET_CLI_TELEMETRY_OPTOUT=true

cd ./ReleaseBuilder
touch ./changelog-news.txt

export UPDATER_KEYFILE="$(realpath ./testfile.key1)"
dotnet run build Stable \
  --version=%head_version \
  --keep-builds=true \
  --disable-docker-push=true \
  --disable-authenticode=true \
  --disable-signcode=true \
  --disable-notarize-signing=true \
  --disable-gpg-signing=true \
  --disable-s3-upload=true \
  --disable-github-upload=true \
  --disable-update-server-reload=true \
  --disable-discourse-announce=true \
  --password=test1234 \
  --compile-only=true \
  --targets %{rel_type}-gui.zip \
  --targets %{rel_type}-cli.zip \
  --targets %{rel_type}-agent.zip


%install
install -d %{buildroot}%{_libdir}/{%{name},%name-cli,%{name}-agent}
install -d %{buildroot}{%{_bindir},%{_unitdir},/etc/sysconfig}

# Copy the applications files to their respective
# application directory
for build_dir in ./ReleaseBuilder/build-temp/%{rel_type}*; do
  TAIL_NAME="$(basename "$build_dir" | cut '-d-' -f3)"
  if [ -d "%{buildroot}%{_libdir}/%{name}-$TAIL_NAME" ]; then
    cp -a "$build_dir"/* "%{buildroot}%{_libdir}/%{name}-$TAIL_NAME"
  else
    cp -a "$build_dir"/* %{buildroot}%{_libdir}/%{name}
  fi
done

# For later
SHARED_RESRCS='./ReleaseBuilder/Resources/shared'
FEDORA_RESRCS='./ReleaseBuilder/Resources/fedora'

# Move the icons in to place
install -Dm 0644 "$SHARED_RESRCS/pixmaps/%{name}.png" \
  -t %{buildroot}%{_datadir}/pixmaps
install -Dm 0644 "$SHARED_RESRCS/pixmaps/%{name}.svg" \
  -t %{buildroot}%{_datadir}/pixmaps

# Install symlinks
for source_exec in $(
  find \
    %{buildroot}%{_libdir} \
    -type f \
    -executable \
    -not -name '*.dll'
); do
  DIRNAME="$(basename "$(dirname "$source_exec")")"
  SOURCE_NAME="$(basename "$source_exec")"

  case "$SOURCE_NAME" in
    'Duplicati.Agent')
      ln -sv "%{_libdir}/$DIRNAME/$SOURCE_NAME" \
        %{buildroot}%{_bindir}/duplicati-agent
      ;;
    'Duplicati.GUI.TrayIcon')
      ln -sv "%{_libdir}/$DIRNAME/$SOURCE_NAME" \
        %{buildroot}%{_bindir}/duplicati
      ;;
  esac
done

# Install wrapper scripts
for source_file in %sources; do
  SOURCE_NAME="$(basename "$source_file")"

  if [ "$SOURCE_NAME" != "$(basename '%{SOURCE0}')" ]; then
    install -Dm 0755 "$source_file" \
      -t %{buildroot}%{_bindir}
  fi
done

# Install desktop file
install -Dm 0644 "$SHARED_RESRCS/desktop/%{name}.desktop" \
  -t %{buildroot}%{_datadir}/applications

# Install the metainfo file
install -Dm 0644 "$SHARED_RESRCS/metainfo/%{app_id}.metainfo.xml" \
  -t %{buildroot}%{_metainfodir}

# Install the service:
for service_file in "$FEDORA_RESRCS/systemd"/*.service; do
  install -Dm 0644 "$service_file" \
    -t %{buildroot}%{_unitdir}
done
for config_file in "$FEDORA_RESRCS/systemd"/*.default; do
  TARGET_NAME="$(basename -s '.default' "$config_file")"
  install -Dm 0644 "$config_file" \
    "%{buildroot}/etc/sysconfig/$TARGET_NAME"
done
install -Dm 0644 "$FEDORA_RESRCS/systemd/%{name}-agent.preset" \
  %{buildroot}%{_presetdir}/50-%{name}-agent.preset


%post
%if "%{name}" == "duplicati"
touch --no-create %{_iconsdir}/hicolor || :
gtk-update-icon-cache \
  --quiet %{_iconsdir}/hicolor 2> /dev/null|| :
%endif

%if "%{name}" == "duplicati-agent"
%systemd_post %{name}-agent.service
%else
%systemd_post %{name}.service
%endif


%preun
%if "%{name}" == "duplicati-agent"
%systemd_preun %{name}-agent.service
%else
%systemd_preun %{name}.service
%endif


%postun
%if "%{name}" == "duplicati-agent"
%systemd_postun_with_restart %{name}-agent.service
%else
%systemd_postun_with_restart %{name}.service
%endif


%posttrans
%if "%{name}" == "duplicati"
gtk-update-icon-cache %{_iconsdir}/hicolor &>/dev/null || :
%endif


%files
%{_libdir}/%{name}
%{_bindir}/{%{name},%{name}-aescrypt,%{name}-autotune-tool}
%{_bindir}/%{name}-autoupdater
%{_bindir}/{%{name}-backend-tester,%{name}-backend-tool}
%{_bindir}/{%{name}-cli,%{name}-configure,%{name}-database-tool}
%{_bindir}/{%{name}-recovery-tool,%{name}-secret-tool}
%{_bindir}/{%{name}-server,%{name}-server-util}
%{_bindir}/%{name}-service
%{_bindir}/{%{name}-snapshots,%{name}-source-tool}
%{_bindir}/%{name}-sync-tool
%{_datadir}/applications/%{name}.desktop
%{_datadir}/pixmaps/%{name}.*
%{_metainfodir}/%{app_id}.metainfo.xml
%{_unitdir}/%{name}.service
/etc/sysconfig/%{name}
%license ./LICENSE
%doc ./README* ./SECURITY.md ./changelog.txt


%files          cli
%{_libdir}/%{name}-cli
%{_bindir}/{%{name}-aescrypt,%{name}-autotune-tool}
%{_bindir}/%{name}-autoupdater
%{_bindir}/{%{name}-backend-tester,%{name}-backend-tool}
%{_bindir}/{%{name}-cli,%{name}-configure,%{name}-database-tool}
%{_bindir}/{%{name}-recovery-tool,%{name}-secret-tool}
%{_bindir}/{%{name}-server,%{name}-server-util}
%{_bindir}/%{name}-service
%{_bindir}/{%{name}-snapshots,%{name}-source-tool}
%{_bindir}/%{name}-sync-tool
%{_unitdir}/%{name}.service
/etc/sysconfig/%{name}
%license ./LICENSE
%doc ./README* ./SECURITY.md ./changelog.txt


%files          agent
%{_libdir}/%{name}-agent
%{_bindir}/{%{name}-service,%{name}-agent}
%{_unitdir}/%{name}-agent.service
/etc/sysconfig/%{name}-agent
%{_presetdir}/50-%{name}-agent.preset
%license ./LICENSE
%doc ./README* ./SECURITY.md ./changelog.txt


%changelog
%autochangelog
