# Base image: Aider's benchmark image (Python, Go, Rust, Node, Java, C++ toolchains). Build it first, see README.
FROM aider-benchmark
RUN uv pip install --system --no-cache-dir "evalplus @ git+https://github.com/evalplus/evalplus@26d6d00bb1fd0fa37f39c99d5290da67891d1c5e"
RUN curl -fsSL -o /tmp/oc.tgz https://opencode.ai/files/bin/2.5.1/opencode-linux-arm64.tar.gz \
 && echo "6afc1b953127381518082622e338aec53d4f11f4840d99c3123e3b8845f23372  /tmp/oc.tgz" | sha256sum -c - \
 && tar -xzf /tmp/oc.tgz -C /usr/local/bin && rm /tmp/oc.tgz && opencode --version
