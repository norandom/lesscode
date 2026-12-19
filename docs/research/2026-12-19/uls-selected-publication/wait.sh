#!/bin/sh
if [ "$3" = lesscode_core ]; then
  while [ ! -f /trial/ready ]; do sleep 2; done
fi
exec "$@"
