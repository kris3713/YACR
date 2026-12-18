# Creating an rpm spec file

This document is a guide for **AI agents** creating a new package spec in this
repository. Read it in full before writing anything, then follow it exactly.

> **Scope: create only the spec file (and any committed files it references).**
> Do **not** run builds, tests, linters, installs, or release/publish tooling on
> your own initiative — no `just build-to-copr`, `just build-in-container`,
> `just test-update-script`, `rpmbuild`, Copr pushes, or the update-scripts in
> `packages/*/update-script`. Do **not** commit or push anything either. After
> creating the spec, **ask the user** whether they want you to test the package
> by building it with `just build-in-container <pkg-name>`, or whether they
> would rather build it themselves — and follow their answer. A human will
> review and run any other verification afterwards. The only exception is if
> the user **explicitly asks** you to build/test — in that case, follow the
> user's request and nothing more.

## What a package is

The unit of work is one directory in `packages/`:

```
packages/<name>/
├── <name>.spec            # required — the deliverable
├── <name>.desktop         # optional — committed desktop file, referenced via Source1
├── <icon files>           # optional — committed assets the spec installs
└── update-script          # optional — DO NOT create one unless explicitly asked
```

- The directory name, the spec basename, and the rpm `Name:` must match exactly
  (lowercase).
- A multi-variant package (e.g. `cudatext`, `devtoys`) shares one `.desktop`
  and `Conflicts:` list between its `<variant>.spec` files.
- `packages/README.md` is **auto-generated** by CI (spec basenames +
  `removed-packages.txt`). Never hand-edit it.

## Building from source vs. precompiled binaries

**Always prioritize building from source.** Check the project's release page and
published artifacts first: if upstream publishes a source archive (a `.tar.gz` /
`.tar.xz` of the tree, or an auto-generated source tarball), the spec must build
from it — `%prep` → `%build` → `%install`, exactly like the skeleton below. This
is the default for every binary/GUI package.

Use a **precompiled binary** in `Source0` — with no `%build` step — **only** when
building from source is impossible or genuinely infeasible, for example:

- the project publishes no source at all (closed-source/proprietary vendors), or
- the only published artifacts are precompiled (e.g. a vendor-published zip/tarball
  of a prebuilt binary) and there is no viable source to build.

In that fallback case, install the vendor's prebuilt archive directly into
`/opt/<AppName>/` — see `packages/devtoys/devtoys-cli.spec` (a portable zip of a
prebuilt binary with no `%build`).

If you cannot tell whether a source archive is available, **still prefer source** —
do not default to a precompiled binary. State your decision and the reason in
your final report.

## Conventions

### Binary / GUI packages

Most GUI/binary packages follow this layout (see `packages/cudatext/`,
`packages/capscroll/`, `packages/devtoys/`):

```spec
%global         app_name <AppName>       # display name (used for /opt/<AppName>)
%global         debug_package %nil

Name:           <name>                    # lowercase, matches dir + spec basename
Version:        <upstream version>
Release:        1%{?dist}
Summary:        <one-line summary>

License:        <SPDX license>
URL:            <upstream URL>

Source0:        <source archive URL>
                # building from source is the default — only use a precompiled
                # binary archive here when building from source is impossible
Source1:        %{name}.desktop      # only if a committed .desktop file is used

ExclusiveArch:  x86_64                   # omit only for noarch packages

BuildRequires:  <build deps>
Requires:       <runtime deps>           # optional

%description
<paragraph describing the app>

%prep
%setup -q -n ./%{name}-%{version}        # adjust -n if the archive's top dir differs

%install
rm -rf %{buildroot}
install -d %{buildroot}{/opt/%{app_name},%{_bindir},%{_datadir}/applications}
# ... install files into /opt/%{app_name} ...
install -D -m 0644 %{SOURCE1} -t %{buildroot}%{_datadir}/applications
ln -sv /opt/%{app_name}/<binary> %{buildroot}%{_bindir}/<binary>
# install the icon:
# %__install -D -m 0644 <icon> %{buildroot}%{_iconsdir}/hicolor/512x512/apps/<name>.png

%files
/opt/%{app_name}
%{_bindir}/<binary>
%{_datadir}/applications/%{name}.desktop
%{_iconsdir}/hicolor/512x512/apps/<name>.png
%license <license file>
%doc # Files like README.md, CHANGES.md, and SECURITY should go here.

%changelog
%autochangelog
```

Notes:

- Install into `/opt/<AppName>/` — not into `/usr` — when the app ships its files
  as a directory. If the GUI package is distributed as a **single binary**,
  do **not** create an `/opt/<AppName>/` directory: install the binary directly
  into `%{_bindir}` (and supporting files like the `.desktop`, icon, and
  polkit/`metainfo` files into their standard locations), like
  `packages/jdsystemmonitor/jdsystemmonitor.spec` does. For such specs, the
  `%__provides_exclude_from` / `%__requires_exclude_from` excludes target the
  bindir binary (e.g. `^%{_bindir}/%{name}$`) rather than `/opt`.
  - For Electron, Tauri-CEF, and similar packages,
    use `%__provides_exclude_from` / `%__requires_exclude_from`
    so rpmbuild does not create redundant Provides and Requires
    for the package.
- For plain binary packages that install to system dirs (like the `jq` example),
  skip the `/opt` layout and symlink dance — install normally under `%_bindir`
  and `%files` accordingly. There is no single mandatory layout; follow the
  closest matching package as the template.
- `%license` belongs in `%files`. Add `%doc` for documentation files shipped in
  the archive if appropriate.
- The `%changelog` + `%autochangelog` pair is **required** (add
  `scripts/add-changelog-to-specs` never touches it — just include it in the new
  spec).

### Flutter packages

For packages built with Flutter, AI agents must `unset CFLAGS CXXFLAGS` or
`unset CFLAGS CXXFLAGS LDFLAGS` in the `%build` section (before `flutter build`),
e.g. `packages/sly/sly.spec`, `packages/plezy/plezy.spec`,
`packages/fladder/fladder.spec`, and `packages/mornye/mornye.spec`.

### Python packages

See `packages/python-click/` and `packages/tlpui/`. Conventions:

- Name: `python-<pypi_name>` (rpm name, directory name, spec basename).
- `Epoch: 1` — always present for python packages.
- No `ExclusiveArch`; `BuildArch: noarch`.
- `Source0: %pypi_source` (with `%pypi_source` expansion from the `pypi_name`
  global — the repo uses `%global pypi_name <pypi name>` and
  `%global python_name python3-<pypi_name>`).
- `%pyproject_buildrequires` + `%build %pyproject_wheel` +
  `%install %pyproject_install` + `%pyproject_save_files`.
- `%package -n %python_name` for the payload subpackage (`python3-<name>`).
- `%changelog` + `%autochangelog` at the end.

### Variant specs (one package, multiple variants)

See `packages/cudatext/`, `packages/devtoys/`, `packages/figma-linux/`.

- One shared `.desktop` file in the package directory, referenced as
  `Source1: %{name}.desktop`.
- Each variant spec is a copy of the base spec that differs only in:
  `%global`s (name/variant/arch), `Requires:`, the rpm `Name:` (mirrors the
  spec filename, e.g. `cudatext-qt5`), and the `Conflicts:` list (every other
  variant).
- Keep variants in sync: if you touch one, mirror the same change into the
  others.

### The `.desktop` file

Committed in the package directory and referenced from the spec via
`Source1: %{name}.desktop` (the build copies non-spec files into
`build/SOURCES/` — remember basename-only, so no two packages may reuse a
filename). Convention:

```ini
[Desktop Entry]
Type=Application
Name=<AppName>
Comment=<summary>
Exec=<name>
Terminal=false
Categories=<category>
Icon=<name>
```

`Exec` must resolve via the symlink installed in `%_bindir`. Icon names usually
match the rpm name (see the 512x512 apps icon above).

## Version

Set `Version:` to the latest upstream release. Determine it from the project's
releases (the source/tag you were asked to target) — do not invent or copy a
stale number. Upstream version bumps are handled later by the CI `update-script`;
do not guess or "bump" versions yourself.

## What you must NOT do

- Do not run builds, `just build-to-copr`, `just build-in-container`,
  `rpmbuild`, `just test-update-script`, or anything that downloads/builds/tests
  on your own initiative. The only build you may run is `just build-in-container
  <pkg-name>`, and only with the user's explicit go-ahead — ask first (see the
  "After creating the spec" section). Nothing else gets built or tested by you.
- Do not use a precompiled binary just because it is easier — building from source is the default; precompiled binaries are the exception (see the source-vs-binary section).
- Do not edit `packages/README.md` — it is auto-generated.
- Do not create or modify `update-script` unless asked. (If you are asked, it
  must follow the contract documented in `AGENTS.md`: source
  `../constants.fish`, query the upstream version URL with
  `scripts/parse-json`/`parse-xml`/`parse-html`, rewrite every `Version:` line
  in the directory, and `exit 1` loudly on failure.)
- Do not edit other packages' specs or files.
- Do not commit, push, or open pull requests unless asked.

## After creating the spec

Stop. Report what you created and what is intentionally missing (e.g. an
`update-script` was not created), and state explicitly whether the spec builds
from source or installs a precompiled binary — the latter must be the exception,
with the reason given. Then ask the user, via a question:

- may you build the package now via `just build-in-container <pkg-name>` so you
  can smoke-test it, or
- would the user rather build it themselves?

If the user says no (or would rather build it themselves), **do not build** —
leave verification to them and stop. If the user says yes, run exactly
`just build-in-container <pkg-name>` and stop there — no commits, no pushes,
nothing else. Commits and anything beyond the build belong to a human or to the
explicit user request.
