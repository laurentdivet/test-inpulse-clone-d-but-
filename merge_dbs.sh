#!/bin/bash
set -e

DB_TARGET="inpulse"
MYSQL_USER="root"

echo "⚡ Fusion des bases dans $DB_TARGET..."

# --- TastyIgniter ---
echo "📥 Export TastyIgniter..."
mysqldump -u $MYSQL_USER tastyigniter > tastyigniter.sql
sed -i '' -E 's/`([a-zA-Z0-9_]+)`/`ti_\1`/g' tastyigniter.sql
mysql -u $MYSQL_USER $DB_TARGET < tastyigniter.sql

# --- OpenSourcePOS ---
echo "📥 Export OpenSourcePOS..."
mysqldump -u $MYSQL_USER opensourcepos > opensourcepos.sql
sed -i '' -E 's/`([a-zA-Z0-9_]+)`/`osp_\1`/g' opensourcepos.sql
mysql -u $MYSQL_USER $DB_TARGET < opensourcepos.sql

# --- ospos ---
echo "📥 Export ospos..."
mysqldump -u $MYSQL_USER ospos > ospos.sql
sed -i '' -E 's/`([a-zA-Z0-9_]+)`/`osp2_\1`/g' ospos.sql
mysql -u $MYSQL_USER $DB_TARGET < ospos.sql

echo "✅ Fusion terminée !"

