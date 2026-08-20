#!/bin/bash
set -euo pipefail

# ossperf spricht S3-kompatible Dienste ueber s3cmd an. Der Endpunkt kommt daher
# aus dieser Konfigurationsdatei und nicht aus einem Aufrufparameter.
# host_bucket traegt denselben Wert wie host_base und enthaelt keinen
# Bucket-Platzhalter. Damit adressiert s3cmd im Path-Style (Anforderung A5).

cat > /root/.s3cfg <<EOF
host_base = ${S3_ENDPOINT}
host_bucket = ${S3_ENDPOINT}
bucket_location = us-east-1
use_https = False
access_key = ${S3_ACCESS_KEY}
secret_key = ${S3_SECRET_KEY}
signature_v2 = False
EOF

exec "$@"