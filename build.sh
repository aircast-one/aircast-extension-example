#!/bin/sh
set -eu
cd "$(dirname "$0")"

id=hello-drone
version=${1:-0.1.0}
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
chmod 755 "$root"

install -D -m 644 hello_drone.py "$root/usr/lib/$id/hello_drone.py"
install -D -m 644 "$id.service" "$root/usr/lib/systemd/system/$id.service"
install -D -m 644 "$id.json" "$root/etc/aircast/extensions/$id.json"

mkdir "$root/DEBIAN"
cat > "$root/DEBIAN/control" <<EOF
Package: $id
Version: $version
Architecture: all
Maintainer: Your Name <you@example.com>
Depends: aircastd, python3
Description: Example extension for Aircast drones
Aircast-Manifest: $(python3 -c 'import json, sys; print(json.dumps(json.load(open(sys.argv[1])), ensure_ascii=False))' "$id.json")
EOF

cat > "$root/DEBIAN/postinst" <<EOF
#!/bin/sh
set -e
systemctl daemon-reload
[ -n "\$2" ] || systemctl enable $id
if systemctl is-enabled --quiet $id; then systemctl restart $id; fi
EOF

cat > "$root/DEBIAN/prerm" <<EOF
#!/bin/sh
set -e
if [ "\$1" = remove ]; then systemctl disable --now $id; fi
EOF
chmod 755 "$root/DEBIAN/postinst" "$root/DEBIAN/prerm"

mkdir -p dist
dpkg-deb --build --root-owner-group "$root" "dist/${id}_${version}_all.deb"
