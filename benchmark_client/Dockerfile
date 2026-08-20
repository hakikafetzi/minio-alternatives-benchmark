FROM debian:bookworm-slim

# Feste Staende nach Anforderung A2
ARG OSSPERF_COMMIT=5ddf4fb921e7024c17c0c23bf45a29cf859f0d2f
ARG S3CMD_VERSION=2.4.0

RUN apt-get update && apt-get install -y --no-install-recommends \
        bc \
        parallel \
        iputils-ping \
        curl \
        ca-certificates \
        python3 \
        python3-pip \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install --break-system-packages "s3cmd==${S3CMD_VERSION}"

# GNU parallel wartet sonst beim ersten Aufruf auf eine Bestaetigung
RUN mkdir -p /root/.parallel && touch /root/.parallel/will-cite

RUN curl -fsSL "https://github.com/christianbaun/ossperf/raw/${OSSPERF_COMMIT}/ossperf.sh" \
        -o /usr/local/bin/ossperf.sh \
    && chmod +x /usr/local/bin/ossperf.sh

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

WORKDIR /work

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]