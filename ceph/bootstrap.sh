#!/bin/bash
set -euo pipefail

# Der Monitor muss unter der Container-Adresse erreichbar sein, nicht unter
# 127.0.0.1, damit das Messwerkzeug aus dem Compose-Netz zugreifen kann.
IP=$(hostname -i | awk '{print $1}')
FSID=$(uuidgen)

cat > /etc/ceph/ceph.conf <<EOF
[global]
fsid = $FSID
mon initial members = a
mon host = $IP
public network = $IP/16
auth cluster required = cephx
auth service required = cephx
auth client required = cephx
osd pool default size = 1
osd pool default min size = 1
osd crush chooseleaf type = 0
mon allow pool size one = true
EOF

ceph-authtool --create-keyring /tmp/ceph.mon.keyring --gen-key -n mon. --cap mon 'allow *'
ceph-authtool --create-keyring /etc/ceph/ceph.client.admin.keyring --gen-key -n client.admin \
  --cap mon 'allow *' --cap osd 'allow *' --cap mds 'allow *' --cap mgr 'allow *'
ceph-authtool /tmp/ceph.mon.keyring --import-keyring /etc/ceph/ceph.client.admin.keyring

monmaptool --create --add a "$IP" --fsid "$FSID" /tmp/monmap
mkdir -p /var/lib/ceph/mon/ceph-a
ceph-mon --mkfs -i a --monmap /tmp/monmap --keyring /tmp/ceph.mon.keyring
chown -R ceph:ceph /var/lib/ceph/mon
ceph-mon -i a

mkdir -p /var/lib/ceph/mgr/ceph-a
ceph auth get-or-create mgr.a mon 'allow profile mgr' osd 'allow *' mds 'allow *' \
  -o /var/lib/ceph/mgr/ceph-a/keyring
chown -R ceph:ceph /var/lib/ceph/mgr
ceph-mgr -i a

mkdir -p /var/lib/ceph/bootstrap-osd
ceph auth get client.bootstrap-osd -o /var/lib/ceph/bootstrap-osd/ceph.keyring

losetup -D || true

dd if=/dev/zero of=/var/lib/ceph/osd.img bs=1M count=4096
LOOP=$(losetup -f --show /var/lib/ceph/osd.img)

ceph-volume raw prepare --bluestore --data "$LOOP"
ceph-volume raw activate --device "$LOOP" --no-systemd
ceph-osd -i 0

until ceph -s 2>/dev/null | grep -q "1 up"; do
    sleep 1
done

mkdir -p /var/lib/ceph/radosgw/ceph-rgw.a
ceph auth get-or-create client.rgw.a osd 'allow rwx' mon 'allow rw' \
  -o /var/lib/ceph/radosgw/ceph-rgw.a/keyring
chown -R ceph:ceph /var/lib/ceph/radosgw

radosgw -n client.rgw.a --rgw-frontends="beast port=7480"

# Der Benutzer laesst sich erst anlegen, wenn das Gateway die Pools erzeugt hat
until radosgw-admin user list >/dev/null 2>&1; do
    sleep 1
done

radosgw-admin user create --uid=benchmark --display-name=benchmark \
  --access-key="${S3_ACCESS_KEY}" --secret-key="${S3_SECRET_KEY}"

# Haelt den Container am Leben
tail -f /dev/null

