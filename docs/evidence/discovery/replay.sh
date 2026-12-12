#!/bin/sh
# Usage: sh replay.sh /path/to/lesscode-core /path/to/pinned-checkouts
# Only the checkout names and seeds go into discovery. Verify afterward.
set -eu
core=$1
trees=$2
probe() {
    "$core" deconvolute discover --root "$trees/$1" --lang python \
        --source-root src --test-root tests --reference pyproject.toml \
        --file "src/$1/$2.py" --function "$3" |
        jq -ce --argjson lines "$4" --argjson population "$5" '
          def sites: [.calls.incoming[], .calls.direct_tests[]];
          def found($group; $suffix; $line):
            any($group[]; (.file|endswith($suffix)) and .line==$line);
          select(.visited==$population and .review_required and (.complete|not)) |
          select((sites | map(.call.line) | sort)==($lines|sort)) |
          .seed as $seed | select(all(sites[]; .target==$seed)) |
          select(if $seed.spelling=="get_host" then
            (.calls.alternatives|length)==10 and
            ([.calls.alternatives[]|select(.target.file=="src/werkzeug/wsgi.py" and .target.line==86)]|length)==6
          elif $seed.spelling=="send_from_directory" then
            found(.exports;"flask/__init__.py";24) and
            found(.leads.indirect_tests;"test_blueprints.py";239) and
            found(.leads.indirect_tests;"test_helpers.py";49) and
            any(.calls.outgoing[]; .call.line==573 and .target.spelling=="_prepare_send_file_kwargs") and
            any(.calls.outgoing[]; .call.line==572 and .target==null)
          elif $seed.spelling=="get_debug_flag" then
            found(.leads.assignments;"flask/app.py";628) and
            found(.leads.field_mentions;"flask/app.py";653) and
            found(.leads.field_mentions;"flask/app.py";654) and
            found(.leads.other_receivers;"test_cli.py";378)
          elif $seed.spelling=="format_filename" then
            found(.leads.assignments;"click/exceptions.py";273) and
            found(.leads.field_mentions;"click/exceptions.py";278)
          else true end) |
          {snapshot, visited, function:.seed.spelling,
           sites: [sites[].call | [.file,.line,.owner]],pack:.inventory.pack_sha256}'
}
probe click utils format_filename '[273,745,882,891,899,908,917,926,146,104,105,106,107,108]' 45
probe itsdangerous encoding base64_decode '[230,113,37,21,27]' 14
probe werkzeug sansio/utils get_host '[234,106,37]' 84
probe flask helpers send_from_directory '[326,100,96]' 65
probe flask helpers get_debug_flag '[628,369,981,495,346]' 65
