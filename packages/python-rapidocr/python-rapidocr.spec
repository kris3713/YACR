%global         repo_name RapidOCR
%global         alt_pypi_name python3-%{srcname}
%global         pypi_name %name
%global         srcname %(v="%{repo_name}"; echo "${v,,}")

Name:           python-%{srcname}
Version:        3.10.1
Release:        1%{?dist}
Summary:        Awesome OCR Library

License:        Apache-2.0
URL:            https://github.com/RapidAI/%{repo_name}

Source:         %{url}/archive/refs/tags/v%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  pyproject-rpm-macros
BuildRequires:  pkgconfig pkgconfig(python)
BuildRequires:  python3dist(setuptools-scm)
BuildRequires:  python3dist(wheel)
BuildRequires:  python3dist(shapely)
BuildRequires:  python3dist(omegaconf)
BuildRequires:  python3dist(colorlog)
BuildRequires:  python3dist(opencv)
BuildRequires:  python3dist(pillow)
BuildRequires:  python3dist(pyclipper)
BuildRequires:  python3dist(tqdm)
BuildRequires:  python3dist(pip)

# Test dependencies
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(onnxruntime)

%description
Open source OCR for the security of the digital world.

%package -n     %{alt_pypi_name}
Summary:        %{summary}
%{?python_provide:%python_provide %{alt_pypi_name}}

%description -n %{alt_pypi_name}
Open source OCR for the security of the digital world.


%prep
%autosetup -p1 -n ./%{repo_name}-%{version}/python

# Fix dep on opencv
sed -i ./requirements.txt -e 's/opencv-python-headless/opencv/'


%generate_buildrequires
export SETUPTOOLS_SCM_PRETEND_VERSION=%version
%pyproject_buildrequires


%build
export SETUPTOOLS_SCM_PRETEND_VERSION=%version
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files '%srcname'


%files -n %{alt_pypi_name} -f %{pyproject_files}
%{_bindir}/%{srcname}
%doc ./README.md
%license ./LICENSE

%changelog
%autochangelog

