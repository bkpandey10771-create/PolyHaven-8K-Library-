FROM python:3.12-slim
ARG BLENDER_VERSION=5.2.5
ARG BLENDER_MAJOR=5.2
ENV DEBIAN_FRONTEND=noninteractive BLENDER_EXECUTABLE=/opt/blender/blender BLENDER_WORKSPACE=/data/workspace MCP_HOST=0.0.0.0 MCP_PORT=8000 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl xz-utils ffmpeg libx11-6 libxxf86vm1 libxi6 libxfixes3 libxrender1 libxkbcommon0 libsm6 libgl1 libegl1 libdbus-1-3 libfontconfig1 libfreetype6 libharfbuzz0b libopenal1 libsndfile1 libtbb12 libwayland-client0 libdecor-0-0 libgomp1 libstdc++6 && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /opt/blender /data/workspace && curl -fL "https://download.blender.org/release/Blender${BLENDER_MAJOR}/blender-${BLENDER_VERSION}-linux-x64.tar.xz" -o /tmp/blender.tar.xz && tar -xJf /tmp/blender.tar.xz --strip-components=1 -C /opt/blender && rm /tmp/blender.tar.xz && /opt/blender/blender --version | head -n 2
WORKDIR /app
COPY . /app
RUN python -m pip install --no-cache-dir --upgrade pip && python -m pip install --no-cache-dir -e ".[mcp]"
EXPOSE 8000
CMD ["python", "cloud/blender_mcp_server.py"]
