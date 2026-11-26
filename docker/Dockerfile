# Build context: this docker/ folder.
#   docker build -t aceder/axelcederweb:latest docker/
# The container clones the repo into /srv/repo on first start, `git pull`s on
# every restart, and nginx serves /srv/repo/site only.
FROM nginx:1.29-alpine

RUN apk add --no-cache git dos2unix \
 && mkdir -p /srv/repo \
 && rm -rf /usr/share/nginx/html/*

COPY entrypoint.sh /entrypoint.sh
COPY nginx.conf /etc/nginx/conf.d/default.conf
RUN dos2unix /entrypoint.sh /etc/nginx/conf.d/default.conf && chmod +x /entrypoint.sh

WORKDIR /srv/repo
EXPOSE 80
ENTRYPOINT ["/bin/sh", "/entrypoint.sh"]
CMD ["nginx", "-g", "daemon off;"]
