# ClusterFuzzLite build image for the Python harnesses in tests/fuzz/. The base image
# ships atheris. scripts/check-builder-age requires a digest at least a week old.
FROM gcr.io/oss-fuzz-base/base-builder-python@sha256:519fa5a987e08af36052cb26ca80a0e6005b95b8c36acccf858b68a00b24bbd9
COPY . $SRC/mediaplayer
WORKDIR $SRC/mediaplayer
COPY .clusterfuzzlite/build.sh $SRC/
