%global         alt_name %(v='%{repo_name}'; echo "${v,,}")
%global         repo_name %%(v="$(echo %name | sed 's/-//')"; echo "${v^^}")
%global         pypi_name %%(echo %name | tr '-' '_')
%global         debug_package %nil

%global         _description %{expand:
A GTK-UI to change TLP configuration files easily. It has the aim
to protect users from setting bad configuration and to deliver a
basic overview of all the valid configuration values.
}

Name:           tlp-ui
Version:        1.11.0
Release:        1%{?dist}
Summary:        GTK UI for tlp

License:        GPL-2.0-or-later
URL:            https://github.com/d4nj1/%{repo_name}

Source0:        https://files.pythonhosted.org/packages/source/t/%{pypi_name}/%{pypi_name}-%{version}.tar.gz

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
%pyproject_save_files -l %alt_name


%check
%pyproject_check_import -t


%files -f %pyproject_files
%{_bindir}/%{alt_name}
%doc ./README.md
%license ./{LICENSE,COPYING}.md


%changelog
%autochangelog
