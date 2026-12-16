# Built locally from this repository with packaging/build-rpm.sh, which
# makes both sources: the code (git archive) and the vendored crates, so
# the build itself runs offline.

# Rust release builds carry no debug info worth a separate package.
%global debug_package %{nil}
%global app_id io.github.inittux111.VirtManagerNextgen

Name:           virt-manager-nextgen
Version:        1.2.0
Release:        1%{?dist}
Summary:        Create, run and manage QEMU/KVM virtual machines

# The app is GPL-3.0-or-later. Crates built into it: the libvirt bindings
# (virt, virt-sys) are LGPL-2.1-or-later; the rest MIT, MIT OR Apache-2.0,
# Unlicense OR MIT, and Unicode-3.0 (unicode-ident).
License:        GPL-3.0-or-later AND LGPL-2.1-or-later AND MIT AND (MIT OR Apache-2.0) AND (Unlicense OR MIT) AND Unicode-3.0
URL:            https://github.com/inittux111/virt-manager-nextgen
Source0:        %{name}-%{version}.tar.gz
Source1:        %{name}-%{version}-vendor.tar.gz

ExclusiveArch:  x86_64 aarch64

BuildRequires:  cargo >= 1.92
BuildRequires:  rust >= 1.92
BuildRequires:  gcc
BuildRequires:  pkgconfig(gtk4) >= 4.20
BuildRequires:  pkgconfig(libadwaita-1) >= 1.8
BuildRequires:  pkgconfig(libvirt)
BuildRequires:  pkgconfig(libosinfo-1.0)
BuildRequires:  pkgconfig(spice-client-glib-2.0)
BuildRequires:  pkgconfig(gvnc-1.0)
BuildRequires:  pkgconfig(vte-2.91-gtk4)
BuildRequires:  desktop-file-utils
BuildRequires:  appstream

# Shared libraries (GTK, libadwaita, libvirt, libosinfo, SPICE, VNC, VTE)
# are found by rpm from the binary; these add the minimum versions and
# the data the app reads at run time.
Requires:       gtk4%{?_isa} >= 4.20
Requires:       libadwaita%{?_isa} >= 1.8
Requires:       osinfo-db
Requires:       hicolor-icon-theme
# Local QEMU/KVM machines need the libvirt daemon; remote hosts don't.
Recommends:     libvirt-daemon-kvm
Recommends:     libvirt-daemon-config-network
# Shared folders with virtiofs.
Recommends:     virtiofsd

%description
A modern desktop app for virtual machines on QEMU/KVM, through libvirt:
create machines with automatic OS detection, run and snapshot them, use
their screen or text console, change their hardware, and manage the
host's virtual networks and storage pools, here or on other computers
over SSH.

%prep
%autosetup -a 1
mkdir -p .cargo
cat > .cargo/config.toml <<'CFG'
[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "vendor"
CFG

%build
# Keep cargo's cache inside the build tree, never in the home directory.
export CARGO_HOME="$PWD/.cargo-home"
cargo build --release --offline --locked -p virt-manager-nextgen

%install
install -Dpm 0755 target/release/virt-manager-nextgen %{buildroot}%{_bindir}/virt-manager-nextgen
install -Dpm 0644 data/%{app_id}.desktop %{buildroot}%{_datadir}/applications/%{app_id}.desktop
install -Dpm 0644 data/%{app_id}.metainfo.xml %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml
install -Dpm 0644 data/icons/hicolor/scalable/apps/%{app_id}.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/%{app_id}.svg
install -Dpm 0644 data/icons/hicolor/symbolic/apps/%{app_id}-symbolic.svg \
    %{buildroot}%{_datadir}/icons/hicolor/symbolic/apps/%{app_id}-symbolic.svg

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{app_id}.desktop
appstreamcli validate --no-net %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%files
%license LICENSE
%{_bindir}/virt-manager-nextgen
%{_datadir}/applications/%{app_id}.desktop
%{_metainfodir}/%{app_id}.metainfo.xml
%{_datadir}/icons/hicolor/scalable/apps/%{app_id}.svg
%{_datadir}/icons/hicolor/symbolic/apps/%{app_id}-symbolic.svg

%changelog
* Wed Dec 16 2026 Maarten <github@feedmebits.nl> - 1.2.0-1
- Console: controls in the title bar, caption fades out
- Update crates (maintenance check)
- Update pin-project-lite 0.2.17 -> 0.2.19 (0.2.17 was yanked; Security check failed)
- Update crates (maintenance check)
- Toolbox gets xorriso for the test ISO; Fedora tests stop if it can't be made
- Port to virt 0.5.0
- Update crates: Bump virt from 0.4.3 to 0.5.0
- build-rpm.sh: new toolbox gets clippy and rustfmt; names only this Fedora's RPM
- Update crates (maintenance check)
- Docs, CI and tests: Fedora 45

* Mon Nov 02 2026 Maarten <github@feedmebits.nl> - 1.1.0-1
- Debian tests start their own test screen
- Overview: rename button next to Name; Apply keeps working after a rename
- Feature lists: remote computers over SSH in every list
- PLAN.md: health review items; remote hosts over SSH no longer under decided against
- XML random tests: pick returns copies (clean for both Rust 1.92 and current clippy)
- Log file for bug reports, minimum Rust version check, DEVELOPING.md
- Split the three largest UI files into folders of smaller modules
- Harden input handling found in a health review; stress tests for the XML parser
- Weekly security check: cargo audit on GitHub; README: security updates
- README: use at your own risk right below the description
- README: use at your own risk says written from scratch
- README: based on virt-manager, aiming for a more modern-looking virt-manager
- README: Arch package in the release, makepkg on Arch
- Arch PKGBUILD: real version, kept in step by new-version.sh; makepkg on Arch
- Unofficial Arch Linux package (not tested): PKGBUILD and build-arch.sh

* Thu Oct 29 2026 Maarten <github@feedmebits.nl> - 1.0.0-1
- README: credits
- README: guest agent and remote computer setup; libguestfs entry clarified
- Remote computers over SSH, autostart, regression tests
- README: personal-use project, features compared with virt-manager, use at your own risk
- Machine options, network XML editing and an appearance setting

* Thu Oct 29 2026 Maarten <github@feedmebits.nl> - 0.3.0-1
- Tests: PXE check with user networking; network install screenshot within the time limit
- Network install and PXE in the New VM wizard
- CPU layout and model, 3D acceleration, snapshot options, OS type change

* Wed Oct 28 2026 Maarten <github@feedmebits.nl> - 0.2.1-1
- Browse for any disc image for a VM's CD-ROM drive

* Wed Oct 28 2026 Maarten <github@feedmebits.nl> - 0.2.0-1
- Make build-deb.sh independent of build-rpm.sh
- Update CI actions: Bump the actions group with 2 updates

* Wed Oct 28 2026 Maarten <github@feedmebits.nl> - 0.1.7-1
- CI: install SVG support for the Debian 13 tests
- Fix a crash with Windows guests that run the guest agent
- Add the test pipeline, GitHub checks and Dependabot configuration
- Add --latest to build-rpm.sh and build-deb.sh; document the scripts
- Dark graph colours without @media; document Debian 13
- Support Debian 13 (GTK 4.18, libadwaita 1.7)
- Add README.md: building on Fedora (toolbox) and Debian (podman)
- Add build-deb.sh: a Debian package built in a podman container

* Wed Oct 28 2026 Maarten <github@feedmebits.nl> - 0.1.6-1
- Remove the old title menu; update the docs
- Try a stricter GNOME look (test branch)
- Note the optional TPM packages in BUILDING.md

* Wed Oct 28 2026 Maarten <github@feedmebits.nl> - 0.1.5-1
- Add tpm_check and a wizard installer-image test hook

* Wed Oct 28 2026 Maarten <github@feedmebits.nl> - 0.1.4-1
- Let machines use a specific UEFI firmware file

* Wed Oct 28 2026 Maarten <github@feedmebits.nl> - 0.1.3-1
- Simplify the power result handling
- Open consoles only when asked; double-click opens one

* Wed Oct 28 2026 Maarten <github@feedmebits.nl> - 0.1.2-1
- Remember the window; drop the libguestfs switch
- Document maintenance checks and Fedora upgrades
- Use as_chunks for the screen preview pixels
- Don't hold crate updates back on the Rust version
- Add maintenance.sh and check the toolbox's Fedora release

* Wed Oct 28 2026 Maarten <github@feedmebits.nl> - 0.1.1-1
- Point CLAUDE.md at BUILDING.md
- Add BUILDING.md and keep earlier packages between builds
- Document the versioned RPM builds
- Give every RPM build the next version number
- Open each machine's console in its own window
- Add build-rpm.sh: build the RPM in the toolbox from the host
- Give the hardware list a full right-click menu
- Show a live picture of a running machine's screen in its details

* Wed Oct 28 2026 Maarten <claude@feedmebits.nl> - 0.1.0-1
- First release
