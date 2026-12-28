#!/usr/bin/env bash
# A project-owned cluster on a private Unix socket. Never operate on the system cluster.
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
bin=$(pg_config --bindir)
dir=${INCIDENT_DB_DIR:-"$PWD/.incident-db"}
[[ $dir = /* && ! -L $dir && $dir != *"'"* ]] || exit 2
case ${1:-} in
start)
    if [[ ! -d "$dir/data" ]]; then
        mkdir -p "$dir"
        [[ -O $dir && $(stat -c %a "$dir") == 700 ]]
        "$bin/initdb" -D "$dir/data" -U incident --auth-local=trust --auth-host=reject --locale=C -E UTF8 >/dev/null
        printf "listen_addresses = ''\nunix_socket_directories = '%s'\n" "$dir" >> "$dir/data/postgresql.conf"
        touch "$dir/.owned"
    fi
    [[ -f $dir/.owned && -O $dir && $(stat -c %a "$dir") == 700 ]]
    if ! "$bin/pg_ctl" -D "$dir/data" status >/dev/null; then
        "$bin/pg_ctl" -D "$dir/data" -l "$dir/server.log" -w -t 30 start
    fi
    for file in migrations/*.sql; do
        "$bin/psql" -X -v ON_ERROR_STOP=1 -1 -h "$dir" -U incident -d postgres -f "$file" >/dev/null
    done
    ;;
stop)
    if [[ -f $dir/.owned ]] && "$bin/pg_ctl" -D "$dir/data" status >/dev/null; then
        "$bin/pg_ctl" -D "$dir/data" -m fast -w stop
    fi
    ;;
*) echo "Expected start or stop" >&2; exit 2 ;;
esac
