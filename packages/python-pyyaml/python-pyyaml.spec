%global         py_name python3-%{pkg_name}
%global         pkg_name pyyaml
# Debug info is not needed for this python package
%global         debug_package %nil

%global         _description %{expand:
YAML is a data serialization format designed for human readability and
interaction with scripting languages. PyYAML is a YAML parser and
emitter for Python.

PyYAML features a complete YAML 1.1 parser, Unicode support, pickle
support, capable extension API, and sensible error messages.  PyYAML
supports standard YAML tags and provides Python-specific tags that
allow to represent an arbitrary Python object.

PyYAML is applicable for a broad range of tasks from complex
configuration files to object serialization and persistence.
}

Name:           python-%{pkg_name}
Version:        6.0.5
Release:        1%{?dist}
Summary:        YAML parser and emitter for Python

License:        MIT
URL:            https://github.com/yaml/%{pkg_name}

Source0:        %{pypi_source %{pkg_name}}

BuildArch:      noarch

BuildRequires:  pkgconfig pkgconfig(python)
BuildRequires:  gcc-c++
BuildRequires:  python3dist(pip)
BuildRequires:  python3dist(setuptools)
BuildRequires:  python3dist(cython)
BuildRequires:  python3dist(pytest)

%description %_description


%package        -n %py_name
Summary:        %summary

%description -n %py_name %_description


%prep
%autosetup -n ./%{pkg_name}-%{version}
chmod a-x ./examples/yaml-highlight/yaml_hl.py

# remove pre-generated file
rm -rf ./ext/_yaml.c


%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_wheel


%install
%pyproject_install
# Automatically extracted from wheel
%pyproject_save_files -l yaml _yaml


%check
%pyproject_check_import -t


%files -n %py_name -f %pyproject_files
%doc ./CHANGES ./README.md ./examples
%license ./LICENSE

%changelog
%autochangelog
