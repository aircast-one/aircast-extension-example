set shell := ["bash", "-eu", "-o", "pipefail", "-c"]

package VERSION="0.2.0":
    mkdir -p dist
    VERSION={{VERSION}} go run github.com/goreleaser/nfpm/v2/cmd/nfpm@v2.49.2 package --packager deb --target dist/
