# Minimal Dockerfile for CI/CD demonstration
# In production, replace with your actual application
FROM nginx:alpine
LABEL maintainer="Irsymova Alina <SE-2408>"
LABEL project="sre-capstone"

COPY kubernetes/online-boutique.yaml /usr/share/nginx/html/
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
