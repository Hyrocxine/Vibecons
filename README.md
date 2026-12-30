# Vibecons 0.9.0 Beta

Glossy desktop icons, animated hourglasses and polished controls for GNOME.

![Icon sample from this release](Previews/icons.png)

**Download the attached Vibecons-0.9.0-beta.1.tar.gz from Releases.** GitHub’s automatic source archives contain the masters and build tools. See [BUILD.md](BUILD.md) for rebuilding.

This beta includes 745 distinct full-colour designs, 1,835 colour lookup names at nine sizes, 645 symbolic SVGs and 29 Xcursor designs under 112 names. It uses original letter badges for 352 designs in place of unverified brand artwork from the development pack.

![Light GTK 3 widgets](Previews/GTK3-Light.png)
![Dark GTK 3 widgets](Previews/GTK3-Dark.png)

These are native GTK 3 offscreen renders. Both GTK 3.24 and GTK 4.24 parsed the theme files. Full GNOME Shell, Wayland and X11 testing remains open. Please report distribution, GNOME version, scaling and application details with bugs.

Light and dark GTK 3, GTK 4 and GNOME Shell styles, the complete Vibecons icon and Xcursor theme and two blue desktop backgrounds. Previews contains the approved design mockups and two native GTK 3 offscreen widget samples named GTK3-Light and GTK3-Dark. App layouts, window buttons and sidebar icons depend on the application.

## Install as your normal GNOME user

Extract Vibecons-0.9.0-beta.1.tar.gz on Linux on a case-sensitive filesystem. Keep this extracted folder for switching or removing the theme. Run from the folder containing this README with Python 3.9 or newer.

    ./install.sh light

Switch to dark at any time with the same installer.

    ./install.sh dark

With no arguments the installer only copies the themes, icons, cursors and wallpapers. It uses your XDG data directory (normally ~/.local/share). You can choose Vibecons-Light or Vibecons-Dark for legacy applications and Vibecons for icons and cursors in GNOME Tweaks. Both themes are available after either installation. Reopen applications after switching. Log out and in if desktop components keep an old cursor.

## Optional features

    ./install.sh dark --gtk4 --shell --wallpaper

* --gtk4 links the variant's extra CSS into ~/.config/gtk-4.0/gtk.css for applications including libadwaita. This user-wide override is experimental. It follows later light/dark selections made with this installer. Existing unrelated CSS is never replaced. To stop using the override independently, remove only the gtk.css symlink pointing to Vibecons. Applications with private themes or sandboxed settings can look different.
* --shell selects the matching GNOME Shell stylesheet with the User Themes extension installed and enabled. If its schema is unavailable select the Shell style manually. Shell styling varies by GNOME version and dock extension.
* --wallpaper selects the light and dark SVG backgrounds. Otherwise your desktop background is untouched.

## Upgrade and rollback

From a freshly extracted release folder, run these as the same desktop user.

    ./install.sh status
    ./install.sh upgrade
    ./install.sh verify

The installer recognises the previous unversioned setup as 0.0.0. An update stages the incoming files, checks for local changes and retains one previous snapshot. Leave space for the staged copy, the desktop installation and any saved copies. Re-running an upgrade at the same version is a no-op. Running the installer without options installs or upgrades. Light and dark select a variant of the installed files.

    ./install.sh rollback

Rollback swaps the files with the previous snapshot and leaves desktop settings alone. Use status to check versions. A later update replaces the rollback slot. If an upgrade is interrupted, rerun status to complete recovery. If local edits block an upgrade, copy those edits elsewhere and restore the installed files before retrying. Keep the installer and state folder. Verification compares the release to its manifest and the installed folders to their saved digests.

## Uninstall

    ./uninstall.sh

Run from the same desktop account and environment. The installer keeps previous matching folders and setting values in ~/.local/share/vibecons-install (or the XDG equivalent). Keep this directory until you uninstall. Changed settings are left alone. Modified installed folders are moved aside when removing. No root permissions are required. For manual installation copy Icons/Vibecons to ~/.local/share/icons/ and both folders under Themes to ~/.local/share/themes/.

## Licensing

BSD-3-Clause for original Vibecons work. The GNOME symbolic icons and relief adaptations retain CC BY-SA 3.0 US. See [LICENSE](LICENSE), [NOTICE.md](NOTICE.md) and coverage.tsv under assets in the repository or Icons/Vibecons in the release. This independent community project includes AI-assisted illustrations. Desktop application and distribution marks remain the property of their owners.
