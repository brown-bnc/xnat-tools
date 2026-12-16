###################################################################################################
### BASE
### Enables python and installs relevant packages
###################################################################################################
# !NOTE: This must match the `requires-python` version in pyproject.toml
FROM python:3.12.16 AS base

# Install and use uv
COPY --from=ghcr.io/astral-sh/uv:0.13.16 /uv /uvx /bin/
ENV PATH="/xnat-tools/.venv/bin:$PATH" \
    UV_PYTHON_DOWNLOADS=0 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /xnat-tools

# Install the locked runtime dependencies
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-dev

# Install dcm2niix (DICOM to NIfTI conversion)
ENV DCM2NIIX_VERSION=v1.0.20241211
RUN curl -fLO "https://github.com/rordenlab/dcm2niix/releases/download/${DCM2NIIX_VERSION}/dcm2niix_lnx.zip" \
    && unzip dcm2niix_lnx.zip \
    && mv dcm2niix /usr/bin/ \
    && rm dcm2niix_lnx.zip

# Add and install the project
ADD pyproject.toml uv.lock ./
ADD xnat_tools ./xnat_tools
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev

###################################################################################################
### TEST PHASE:
### Adds xnat-tools tests and relevant dependencies
###################################################################################################
FROM base AS test

ENV DENO_VERSION=2.3.7

# Install deno (bids-validator testing)
# TODO #188: If we can run bids-validator in Python this won't be needed at all
RUN curl -fsSL https://github.com/denoland/deno/releases/download/v${DENO_VERSION}/deno-x86_64-unknown-linux-gnu.zip -o deno.zip \
    && unzip deno.zip \
    && mv deno /usr/bin/deno \
    && chmod +x /usr/bin/deno \
    && rm deno.zip


# Install the dev dependency group
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked

# Add the tests directory
ADD tests ./tests


###################################################################################################
### RUNTIME
### Final runtime image of the xnat-tools application
###################################################################################################
# NOTE: This must be the final phase to be consumed properly
FROM base AS runtime
