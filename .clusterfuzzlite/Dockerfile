# ClusterFuzzLite build image for the Python harnesses in tests/fuzz/. The base image
# ships atheris. scripts/check-builder-age requires a digest at least a week old;
# scripts/check-builder-age --update pins the newest one that is.
FROM gcr.io/oss-fuzz-base/base-builder-python@sha256:4b1ece46fb65c8cf16b8bcb5231bdc7b07f81f842efe9cc3fa9f451501b8e5d6
COPY . $SRC/mediaplayer
WORKDIR $SRC/mediaplayer
COPY .clusterfuzzlite/build.sh $SRC/
