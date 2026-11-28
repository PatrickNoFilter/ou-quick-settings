# Changelog

## 0.1.1 (2026-11-28)

- Image builds: `PKGDIR` can be set to `/opt/ou-control-panel` so the generated
  launcher matches the path OU OS ISOs actually use; `OUT` and `STAGE` can also
  be redirected for clean staging.
- Packaging: add `packaging/check.sh` to verify syntax, version seeds and the
  generated `Exec=` line in the built .deb.
- Docs: state the real autostart locations (`/etc/xdg/autostart` for packages,
  `~/.config/autostart` from `/etc/skel` in images) and document the image build.

## 0.1.0 (2026-11-28)

- Release: click-away hole alignment and calendar resize fix.
