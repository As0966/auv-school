#!/bin/bash
# Runs Blender 4.2 or newer. Set BLENDER=/path/to/blender if it is not on your PATH.
# (Blender 3.x is not supported: its denoiser and colour settings differ.)
exec "${BLENDER:-blender}" "$@"
