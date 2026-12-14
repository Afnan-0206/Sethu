#!/usr/bin/env bash
# Ubuntu x86-64. No root access, no changes to installed packages.
set -euo pipefail
cd "$(dirname "$0")/.."
for tool in g++ cmake ninja python3; do command -v "$tool" >/dev/null || { echo "Missing $tool";exit 1; }; done
python3 -c 'import sys; assert sys.version_info >= (3,12), "Use Python 3.12+ (tested 3.14)"'
test -f /usr/include/openssl/evp.h || { echo "Install OpenSSL development headers first"; exit 1; }
arch=$(g++ -print-multiarch)
if [[ ! -f "/usr/include/$arch/curl/curl.h" && ! -f /usr/include/curl/curl.h && ! -f "var/curl/usr/include/$arch/curl/curl.h" ]]; then
    mkdir -p var/curl
    (
        cd var/curl
        version=$(dpkg-query -W -f='${Version}' libcurl4t64)
        apt-get download "libcurl4-openssl-dev=$version"
        dpkg-deb -x libcurl4-openssl-dev*.deb .
    )
fi
if [[ ! -x .venv/bin/python ]]; then python3 -m venv --without-pip .venv; fi
requirements=requirements-research.txt
if [[ "${1:-}" == "--core" ]]; then requirements=backend/requirements.txt; fi
python3 -m pip --python .venv install --only-binary=:all: -r "$requirements"
cd engine
cmake --preset release
cmake --build --preset release
ctest --preset release
