%global         repo_name %(v='%{name}'; echo "${v^^}")
%global         pypi_name tlp_ui
%global         debug_package %nil

%global         _description %{expand:
A GTK-UI to change TLP configuration files easily. It has the aim
to protect users from setting bad configuration and to deliver a
basic overview of all the valid configuration values.
}

Name:           tlpui
Version:        1.11.0
Release:        1%{?dist}
Summary:        GTK UI for tlp

License:        GPL-2.0-or-later
URL:            https://github.com/d4nj1/%{repo_name}

Source0:        %pypi_source
Source1:        %{url}/raw/refs/tags/%{name}-%{version}/%{name}.desktop

BuildArch:      noarch

BuildRequires:  pkgconfig pkgconfig(python)
BuildRequires:  python3dist(pip)
BuildRequires:  python3dist(poetry-core)
BuildRequires:  python3dist(pygobject)
BuildRequires:  python3dist(pyyaml)

%description %_description


%prep
%autosetup -n ./%{pypi_name}-%{version}


%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_wheel


%install
%pyproject_install
# Automatically extracted from wheel
%pyproject_save_files -l %name

install -Dm 0644 %SOURCE1 \
  -t %{buildroot}%{_datadir}/applications

%check
%pyproject_check_import -t


%files -f %pyproject_files
%{_bindir}/%{name}
%{_datadir}/applications/%{name}.desktop
%doc ./README.md
%license ./{LICENSE,COPYING}.md


%changelog
%autochangelog
