# YACR (Yet Another Copr Repository)

This is a **COPR** repository for free/non-free packages that don't have the privilege
of receiving auto-updates, or are not available in the official Fedora repositories.

## Installation Instructions

To install this Copr repository simply run,

```txt
dnf copr enable -y zliced13/YACR
```

## Package Requests

If you want to request a new package to be added, then create a new issue using the **package-request** template.

<!-- spellcheck ignore -->
If the requested package already works fine in other Linux package managers (including but not limited to
**AM** (**A**pp **M**anager), **HomeBrew**, **NixPkgs**, **Flatpak**, and **Snap**) then it most likely not
be added unless there is a really good reason for why it should be added this **COPR** repository.

## Working with AI Agents

This repository is set up so that AI agents can author new packages. To have an AI agent create an rpm
spec file, give it the following prompt:

```txt
I want to package <source-url>/<app-homepage> as an rpm package. Follow the instuctions in docs/creating-an-rpm-spec.md as per the instructions in AGENTS.md
```

The agent is instructed to create only the spec file (and any committed files it references) — it will not
build or test anything unless you explicitly ask it to. Review the resulting `packages/<name>/` directory
before merging.
