
FROM node:20-alpine AS frontend-builder
WORKDIR /app/frontend

COPY frontend/package*.json ./
RUN npm install --legacy-peer-deps && npm cache clean --force
COPY frontend/ ./
RUN npm run build


FROM nginx:alpine

COPY --from=frontend-builder /app/frontend/dist /app/frontend-dist

COPY backend/ /app/backend

COPY entrypoint.sh /app/entrypoint.sh

RUN chmod +x /app/entrypoint.sh

RUN apk add --no-cache \
    python3 \
    openldap \
    cyrus-sasl \
    libffi \
    openssl

RUN apk add --no-cache --virtual .build-deps \
        build-base \
        python3-dev \
        libffi-dev \
        openssl-dev \
        cyrus-sasl-dev \
        openldap-dev \
        py3-pip \
    && pip install --no-cache-dir --break-system-packages -r /app/backend/requirements.txt \
    && apk del .build-deps

COPY default.conf /etc/nginx/conf.d/default.conf

WORKDIR /app

EXPOSE 8092

ENTRYPOINT [ "/app/entrypoint.sh" ]
