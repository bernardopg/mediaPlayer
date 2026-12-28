# ClusterFuzzLite build image for the Python harnesses in tests/fuzz/. The base image
# ships atheris. scripts/check-builder-age requires a digest at least a week old.
FROM gcr.io/oss-fuzz-base/base-builder-python@sha256:1acf413501a9ade1fcce38e141845912d816a63c5397a2fa50b279c211ef5151
COPY . $SRC/mediaplayer
WORKDIR $SRC/mediaplayer
COPY .clusterfuzzlite/build.sh $SRC/
